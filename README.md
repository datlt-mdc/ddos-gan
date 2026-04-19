# DDoS-GAN Ecosystem 🛡️🤖

Welcome to the **DDoS-GAN** project ecosystem. This repository contains a series of research and development tools aimed at leveraging **Generative Adversarial Networks (GANs)** to evaluate and enhance the robustness of machine-learning-based **Intrusion Detection Systems (IDS)**.

The project is split into two main versions, each serving a specific stage of the research.

---

## 📂 Project Structure

### 1. [DDoS-GAN Master (V1)](./ddos-gan-master/)
The original research implementation focused on the core adversarial generation logic.
*   **Goal**: Demonstrate how WGAN-GP can generate adversarial DDoS traffic to bypass MLP and Random Forest detectors.
*   **Key Tech**: PyTorch, WGAN-GP, Scikit-learn.
*   **Best for**: Understanding the core GAN-based attack logic and initial adversarial training results.

### 2. [DDoS-GAN Robustness V2](./ddos-gan-robustness-v2/) 🚀
An enhanced, full-stack suite that transforms the research scripts into a complete system for IDS robustness assessment.
*   **Goal**: Provide a professional evaluation platform with interactive testing and visualization.
*   **Key Features**:
    *   **Full 5-Phase Pipeline**: From baseline training to advanced adversarial hardening.
    *   **Web Dashboard**: Built with **Next.js** and **FastAPI** for real-time traffic generation and detection testing.
    *   **Advanced Analytics**: SHAP-based feature importance analysis to understand detector vulnerabilities.
    *   **Batch Evaluation**: Automated testing of detector robustness across different GAN rounds.
*   **Best for**: Practical IDS testing, production-style evaluation, and interactive demos.

---

## 🛠️ Quick Setup (General)

Each project folder has its own detailed setup instructions. However, the general workflow is:

1.  **Environment**: Python 3.11+, Node.js 18+ (for V2).
2.  **Dataset**: Download **CIC-DDoS2019** and place the `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv` file into the `data/` folder of the respective project.
3.  **Dependencies**: Run `pip install -r requirements.txt` in the project root.

---

## 📝 Citation

If you use this work in your research, please cite:

```bibtex
@misc{ddos-gan-2025,
  title  = {Adversarial DDoS Traffic Generation for IDS Robustness Testing using WGAN-GP},
  year   = {2025},
  note   = {Course project}
}
```

---
*Created with ❤️ for Cybersecurity Research.*
