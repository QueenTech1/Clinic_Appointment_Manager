"""storage.py - reliable JSON persistence for clinic records."""

import json
import os
from models import Clinic


DATA_FILE = "clinic_data.json"


def save(clinic, filename=DATA_FILE):
    """Save clinic data using a temporary file before replacing the main file."""
    temporary = filename + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(clinic.to_dict(), file, indent=4, ensure_ascii=False)
    os.replace(temporary, filename)


def load(filename=DATA_FILE):
    """Load clinic data, or return a new clinic when no data file exists."""
    if not os.path.exists(filename):
        return Clinic()
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict):
            raise ValueError("Clinic data must contain a JSON object.")
        return Clinic.from_dict(data)
    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError(f"Clinic data file is damaged or invalid: {error}")
