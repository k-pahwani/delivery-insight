"""
Configuration file for data file paths.
"""

import os
from pathlib import Path

# Base directory - project root
BASE_DIR = Path(__file__).parent.parent

# Data directory
DATA_DIR = BASE_DIR / "data"

# CSV file paths
CSV_FILES = {
    "warehouses": DATA_DIR / "warehouses.csv",
    "orders": DATA_DIR / "orders.csv",
    "warehouse_logs": DATA_DIR / "warehouse_logs.csv",
    "fleet_logs": DATA_DIR / "fleet_logs.csv",
    "drivers": DATA_DIR / "drivers.csv",
    "clients": DATA_DIR / "clients.csv",
    "feedback": DATA_DIR / "feedback.csv",
    "external_factors": DATA_DIR / "external_factors.csv",
}


def validate_data_files() -> bool:
    """
    Validate that all required data files exist.

    Returns:
        bool: True if all files exist, False otherwise
    """
    missing_files = []
    for name, path in CSV_FILES.items():
        if not path.exists():
            missing_files.append(f"{name}: {path}")

    if missing_files:
        print("ERROR: Missing data files:")
        for file in missing_files:
            print(f"  - {file}")
        return False

    return True
