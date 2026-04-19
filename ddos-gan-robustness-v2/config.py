import os

RAW_DATA_PATH = os.environ.get("RAW_DATA_PATH", "data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv")
PROCESSED_DIR = os.environ.get("PROCESSED_DIR", "data/processed")
DETECTOR_DIR  = os.environ.get("DETECTOR_DIR", "detector")
GAN_DIR       = os.environ.get("GAN_DIR", "gan")
METRICS_DIR   = os.environ.get("METRICS_DIR", "metrics")
FIGURES_DIR   = os.environ.get("FIGURES_DIR", "figures")