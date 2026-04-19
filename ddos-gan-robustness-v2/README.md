# DDoS-GAN Robustness V2: Advanced IDS Evaluation Suite 🛡️📊

**DDoS-GAN Robustness V2** is a complete framework for testing, evaluating, and hardening **Intrusion Detection Systems (IDS)** against adversarial attacks. Building upon the original research, this version introduces a interactive web platform, advanced feature analysis, and a structured robustness assessment pipeline.

## 🚀 Key Features

-   **Interactive Web Dashboard**: A full-stack application (**FastAPI + Next.js**) to visualize DDoS traffic generation and detection results in real-time.
-   **Robustness Pipeline**: Systematic 5-Phase evaluation process (Baseline -> Attack -> Evaluation -> Hardening -> Round 2 Attack).
-   **SHAP Explainability**: Integration of SHAP analysis to identify vulnerable features and understand "why" a detector was fooled.
-   **Batch Testing**: Automated robustness scoring by testing hundreds of adversarial samples against multiple detector architectures (MLP, Random Forest).
-   **Adversarial Training**: One-click scripts to harden your detectors against GAN-generated traffic.

---

## 🏗️ Technical Architecture

The project is divided into three main components:

### 1. Core Logic (ML/GAN)
-   **GAN**: WGAN-GP with gradient penalty for stable training.
-   **Detectors**: PyTorch-based Multilayer Perceptron (MLP) and Scikit-learn Random Forest.
-   **Evaluation**: Metrics for F1-score, Fooling Rate, and Validity Score.

### 2. Backend API (`/api`)
-   Built with **FastAPI**.
-   Provides endpoints for real-time sample generation, detection probability, and batch robustness testing.

### 3. Frontend Dashboard (`/web`)
-   Built with **Next.js 15+** and **Tailwind CSS**.
-   Responsive charts and interactive UI for testing models.

---

## 🛠️ Installation & Setup

### Prerequisites
-   Python 3.11+
-   Node.js 18+
-   CUDA 11.8+ (Recommended for GAN training)

### Step 1: Environment Setup
```bash
# Initialize virtual environment
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows

# Install Python dependencies
pip install -r requirements.txt
```

### Step 2: Data Preparation
1.  Download the **CIC-DDoS2019** dataset from Kaggle.
2.  Place `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` into the `data/` directory.
3.  Preprocess the data:
    ```bash
    python main.py preprocess
    ```

### Step 3: Run the Web App
**Backend:**
```bash
cd api
pip install -r requirements.txt
python main.py
```

**Frontend:**
```bash
cd web
npm install
npm run dev
```

---

## 📈 Usage Workflow

Follow the **Arms Race** pipeline using the `main.py` entry point:

1.  **Phase 1**: Train baseline detector (`python main.py train`)
2.  **Phase 2**: Train GAN Round 1 (`python main.py gan 1`)
3.  **Phase 3**: Evaluate detector against attacks (`python main.py eval 1`)
4.  **Phase 4**: Adversarial Hardening (`python main.py adv_train 1`)
5.  **Phase 5**: Advanced Attack (Round 2) against hardened detector (`python main.py gan 2`)

Use `python main.py shap` to visualize feature vulnerabilities after any phase.

---

## 📊 Result Highlights

| Metric | Baseline (v1) | adversarial Exposure | Hardened (v2) |
|---|---|---|---|
| **F1 Score** | 99.9% | 0.0% (Attack Successful) | 99.9% |
| **Bypass Rate** | 0% | 100% | <1% |

---

## 📜 License
MIT