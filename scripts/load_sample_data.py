import json
import os
import sys

# --- Make sure Python can find the 'backend' package ---
# Get project root folder: one level above 'scripts'
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

# Now this import will work
from backend.db_utils import (
    insert_device,
    insert_scan_result,
    insert_pentest_result
)

# File paths
SCAN_FILE = os.path.join("data", "sample_scan_results.json")
PENTEST_FILE = os.path.join("data", "sample_pentest_results.json")


def load_scan_data():
    with open(SCAN_FILE, "r") as f:
        data = json.load(f)["devices"]

    for d in data:
        insert_device(
            d["ip"], d["model"], d["firmware"], d["location"]
        )
        insert_scan_result(d["ip"], d["ports"])

    print("Loaded simulated scan data into DB.")


def load_pentest_data():
    with open(PENTEST_FILE, "r") as f:
        data = json.load(f)["pentest_results"]

    for d in data:
        insert_pentest_result(
            d["ip"],
            d["issues"],
            d["risk_score"],
            d["rtsp_exposed"],
            d["http_only"],
            d["outdated_firmware"],
            d["default_creds_risk"],
        )

    print("Loaded simulated pentest data into DB.")


if __name__ == "__main__":
    load_scan_data()
    load_pentest_data()
    print("All sample data inserted into database.")
