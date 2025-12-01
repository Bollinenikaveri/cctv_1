import os
import pandas as pd

# Path to training CSV (independent of current working directory)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT_DIR, "data", "training_dataset.csv")


def load_dataset():
    """
    Loads the training dataset and splits it into features (X) and labels (y).
    """
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Training dataset not found at: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    # Features used for prediction
    feature_cols = [
        "rtsp_exposed",
        "http_only",
        "outdated_firmware",
        "default_creds_risk",
        "open_ports_count",
    ]

    X = df[feature_cols]
    y = df["risk_level"]

    return X, y


if __name__ == "__main__":
    X, y = load_dataset()
    print("Dataset loaded successfully.")
    print("Features shape:", X.shape)
    print("Labels distribution:")
    print(y.value_counts())
