Write-Host "========================================"
Write-Host "  Bắt đầu chạy Workflow v2 End-to-End "
Write-Host "========================================"

if (-not (Test-Path "data/processed/X_train.npy")) {
    Write-Host "`n[0/5] Preprocessing Data..."
    python main.py preprocess
    if ($LASTEXITCODE -ne 0) { throw "LỖI: Không tìm thấy dữ liệu hoặc lỗi trong quá trình Preprocess. Hãy chắc chắn bạn đã tải tập tin Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv lưu vào thư mục data/ theo như hướng dẫn trong README.md" }
}

Write-Host "`n[1/5] Training Baseline Detector..."
python main.py train
if ($LASTEXITCODE -ne 0) { throw "Error in Phase 1" }

Write-Host "`n[2/5] Training GAN Round 1 (Attack Phase 1)..."
python main.py gan 1
if ($LASTEXITCODE -ne 0) { throw "Error in Phase 2" }

Write-Host "`n[3/5] Evaluating Detector against Attack Round 1..."
python main.py eval 1
if ($LASTEXITCODE -ne 0) { throw "Error in Phase 3" }

Write-Host "`n[4/5] Adversarial Hardening (Train Robust Detector)..."
python main.py adv_train 1
if ($LASTEXITCODE -ne 0) { throw "Error in Phase 4" }

Write-Host "`n[5/5] Advanced Attack Round 2 (Testing Hardened Detector)..."
# Kèm thêm cờ --verify để xem LLM Gemini check sample tạo ra
python main.py gan 2 --verify
if ($LASTEXITCODE -ne 0) { throw "Error in Phase 5" }

Write-Host "(Optional) Run SHAP Explainability..."
python main.py shap

Write-Host "`n========================================"
Write-Host "  🎉 Workflow hoàn tất 100%! "
Write-Host "========================================"
