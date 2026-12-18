# =============================================================================
# utils/csv_handler.py — Generic CSV Read/Write Utilities
# =============================================================================

import csv
import os
import logging
from typing import List, Dict, Any

logger = logging.getLogger("airport")


def ensure_file(filepath: str, fieldnames: List[str]) -> None:
    """Create a CSV file with headers if it doesn't exist."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    if not os.path.exists(filepath):
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
        logger.info(f"Created data file: {filepath}")


def read_all(filepath: str) -> List[Dict[str, Any]]:
    """Read all rows from a CSV file."""
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return [dict(row) for row in reader]
    except Exception as e:
        logger.error(f"Error reading {filepath}: {e}")
        return []


def write_all(filepath: str, rows: List[Dict[str, Any]], fieldnames: List[str]) -> bool:
    """Overwrite a CSV file with all rows."""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        return True
    except Exception as e:
        logger.error(f"Error writing {filepath}: {e}")
        return False


def append_row(filepath: str, row: Dict[str, Any], fieldnames: List[str]) -> bool:
    """Append a single row to a CSV file (creates file if missing)."""
    try:
        file_exists = os.path.exists(filepath)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(row)
        return True
    except Exception as e:
        logger.error(f"Error appending to {filepath}: {e}")
        return False


def find_by_id(filepath: str, id_field: str, id_value: str) -> Dict[str, Any]:
    """Find a single row by ID field."""
    for row in read_all(filepath):
        if row.get(id_field) == id_value:
            return row
    return {}


def update_by_id(filepath: str, id_field: str, id_value: str,
                  updated_row: Dict[str, Any], fieldnames: List[str]) -> bool:
    """Update a single row identified by id_field=id_value."""
    rows = read_all(filepath)
    found = False
    for i, row in enumerate(rows):
        if row.get(id_field) == id_value:
            rows[i] = updated_row
            found = True
            break
    if found:
        return write_all(filepath, rows, fieldnames)
    return False


def delete_by_id(filepath: str, id_field: str, id_value: str,
                  fieldnames: List[str]) -> bool:
    """Delete a row by id_field=id_value."""
    rows = read_all(filepath)
    new_rows = [r for r in rows if r.get(id_field) != id_value]
    if len(new_rows) < len(rows):
        return write_all(filepath, new_rows, fieldnames)
    return False
