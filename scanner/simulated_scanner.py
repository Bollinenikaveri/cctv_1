import json
import os

# This module simulates CCTV/IP camera scanning using sample JSON data.
# It replaces Nmap + Shodan so that you can run everything safely without network scanning.

DATA_FILE = os.path.join("data", "sample_scan_results.json")


def load_sample_scan_data():
    """
    Reads the simulated scan results from a JSON file.
    Instead of performing a real scan, we load fixed data.
    """
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(f"Sample scan file not found: {DATA_FILE}")

    with open(DATA_FILE, "r") as file:
        data = json.load(file)

    return data


def run_simulated_scan():
    """
    Main function to simulate scanning.
    Returns a list of discovered CCTV devices with ports and metadata.
    """
    print("Running simulated CCTV scan...")

    data = load_sample_scan_data()

    # In real scanning: parse Nmap + Shodan output.
    # Here we already have structured data prepared.
    results = data.get("devices", [])

    print(f"Simulated scan completed. Devices found: {len(results)}")

    return results


if __name__ == "__main__":
    # Manual test run
    devices = run_simulated_scan()
    print(json.dumps(devices, indent=4))
