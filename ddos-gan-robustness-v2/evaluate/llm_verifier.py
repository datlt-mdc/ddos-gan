import os
import json
import numpy as np
import google.generativeai as genai
from dotenv import load_dotenv
from gan.feature_config import FeatureConfig

# Load environment variables
load_dotenv()

import time
import sys
import threading

class Spinner:
    def __init__(self, message="Đang chờ..."):
        self.message = message
        self.running = False
        self.spin_thread = None

    def spin(self):
        spinner_chars = ['|', '/', '-', '\\']
        idx = 0
        while self.running:
            sys.stdout.write(f"\r[LLM-VERIFY] ⏳ {self.message} {spinner_chars[idx]}")
            sys.stdout.flush()
            idx = (idx + 1) % 4
            time.sleep(0.1)

    def __enter__(self):
        self.running = True
        self.spin_thread = threading.Thread(target=self.spin)
        self.spin_thread.start()
        return self

    def __exit__(self, exc_type, exc_value, exc_tb):
        self.running = False
        if self.spin_thread:
            self.spin_thread.join()
        sys.stdout.write('\r' + ' ' * (len(self.message) + 30) + '\r')
        sys.stdout.flush()

def verify_samples_with_gemini(samples: np.ndarray, num_samples_to_check: int = 5, model_name: str = "gemini-3-flash-preview"):
    """
    Sử dụng Gemini để đánh giá xem các mẫu DDoS sinh ra có hợp lý về mặt logic mạng hay không.
    Sử dụng gemini-3-flash-preview (bản mới nhất khả dụng trong môi trường).
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[LLM-VERIFY] ⚠️ Không tìm thấy GEMINI_API_KEY trong environment variables. Bỏ qua bước kiểm tra.")
        return [], []
        
    genai.configure(api_key=api_key)
    
    print(f"\n[LLM-VERIFY] Khởi động kiểm tra với {model_name}...")
    
    # Lấy ngẫu nhiên num_samples_to_check samples
    num_samples = min(num_samples_to_check, len(samples))
    indices = np.random.choice(len(samples), num_samples, replace=False)
    selected_samples = samples[indices]
    
    # Load config để map tên cột
    feat_cfg = FeatureConfig()
    
    core_idx = feat_cfg.functional_idx[:15] # 15 tính năng quan trọng nhất
    important_features = [feat_cfg.feature_names[i] for i in core_idx]
    
    samples_json = []
    # Sử dụng chính index thực tế trong mảng gốc làm Sample_ID
    for i, row in zip(indices, selected_samples):
        sample_dict = {"Sample_ID": int(i)}
        for f_idx, f_name in zip(core_idx, important_features):
            val = float(row[f_idx])
            sample_dict[f_name] = round(val, 4)
        samples_json.append(sample_dict)
        
    prompt = f"""
Bạn là một chuyên gia về an ninh mạng. Dưới đây là một batch gồm {num_samples} mẫu traffic mạng (được định danh bằng Sample_ID) được sinh ra bởi GAN giả lập tấn công DDoS. 

Dữ liệu:
{json.dumps(samples_json, indent=2)}

Yêu cầu:
1. Đánh giá tính hợp lý logic mạng của từng mẫu (ví dụ: các cờ TCP Flags có hợp lý không, tương quan giữa Packet và Bytes).
2. Lọc ra những mẫu có logic mạng hợp lý, chấp nhận được đối với một cuộc tấn công DDoS.
3. CHỈ TRẢ VỀ MỘT CẤU TRÚC JSON DUY NHẤT (không dùng markdown code block, chỉ chứa JSON raw) với định dạng như sau:
{{
  "valid_sample_ids": [1, 3, 5], 
  "reasoning": "Giải thích ngắn gọn lý do tại sao các mẫu bị loại là phi logic và tại sao các mẫu giữ lại là hợp lý."
}}
"""
    
    try:
        model = genai.GenerativeModel(model_name)
        
        with Spinner("Đang chờ Gemini phân tích dữ liệu (có thể tốn 5-15 giây)...") as spinner:
            start_time = time.time()
            max_retries = 3
            response = None
            
            for attempt in range(max_retries):
                try:
                    response = model.generate_content(prompt)
                    break # Thành công thì thoát vòng lặp
                except Exception as api_err:
                    err_str = str(api_err)
                    if ("503" in err_str or "500" in err_str) and attempt < max_retries - 1:
                        # Thay đổi dòng text của Spinner
                        spinner.message = f"Gemini quá tải (503). Đang thử lại lại lần {attempt+2}/{max_retries}..."
                        time.sleep(3) # Nghỉ 3s trước khi thử lại
                    else:
                        raise api_err # Nếu quá 3 lần hoặc lỗi khác thì văng lỗi
                        
            duration = time.time() - start_time
        
        print(f"[LLM-VERIFY] ✅ Đã nhận phản hồi sau {duration:.1f} giây.")
        
        import re
        # Tìm nội dung giữa cặp dấu ngoặc nhọn đầu tiên và cuối cùng để lấy JSON thô
        json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
        if not json_match:
            raise ValueError("Không tìm thấy cấu trúc JSON trong phản hồi của LLM.")
            
        out_text = json_match.group(0)
        result_json = json.loads(out_text)
        
        valid_ids = result_json.get("valid_sample_ids", [])
        reasoning = result_json.get("reasoning", "")
        
        print(f"\n{'='*60}")
        print("    🛡️  PHÂN TÍCH TỪ CHUYÊN GIA AI (GEMINI 3 FLASH)  ")
        print(f"{'='*60}")
        print(f"📝 LÝ LUẬN KỸ THUẬT:")
        print(f"   {reasoning}")
        print(f"\n✅ KẾT QUẢ LỌC MẪU HỢP LỆ (ID):")
        print(f"   {valid_ids}")
        print(f"{'='*60}\n")
        
        return valid_ids, indices.tolist()
    except json.JSONDecodeError:
        print("[LLM-VERIFY] ❌ Lỗi: Gemini không trả về đúng chuẩn JSON.")
        return [], indices.tolist()
    except Exception as e:
        print(f"[LLM-VERIFY] ❌ Lỗi khi gọi API Gemini: {str(e)}")
        return [], indices.tolist()

def verify_saved_samples(round_id: int, num_samples: int = 10):
    """
    Hàm tiện ích để gọi riêng biệt từ dòng lệnh. Load samples đã lưu và lọc.
    """
    file_path = f"gan/fake_ddos_r{round_id}.npy"
    if not os.path.exists(file_path):
        print(f"[LLM-VERIFY] ⚠️ Không tìm thấy file {file_path}.")
        return
        
    print(f"[LLM-VERIFY] Đang tải mẫu từ {file_path}...")
    samples = np.load(file_path)
    
    valid_ids, sent_indices = verify_samples_with_gemini(samples, num_samples_to_check=num_samples)
    
    if valid_ids:
        # Xoá các mẫu không hợp lệ (mẫu được gửi đi nhưng không lọt vào danh sách valid_ids)
        invalid_ids = list(set(sent_indices) - set(valid_ids))
        if invalid_ids:
            samples = np.delete(samples, invalid_ids, axis=0)
            np.save(file_path, samples)
            print(f"[LLM-VERIFY] 🗑 Đã xoá {len(invalid_ids)} mẫu không hợp lệ dựa trên phản hồi của LLM. Lưu mảng mới vào {file_path}.")
        else:
            print("[LLM-VERIFY] ✨ Toàn bộ mẫu đều hợp lệ! Không cần xoá.")

if __name__ == "__main__":
    print("[MOCK DEMO] Running 10 samples verify with LLM using raw X_train data...")
    try:
        mock_samples = np.load("data/processed/X_train.npy")
        verify_samples_with_gemini(mock_samples, num_samples_to_check=10)
    except Exception as e:
        print("Mock load error:", e)
