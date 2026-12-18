# =============================================================================
# utils/id_generator.py — Unique ID Generation
# =============================================================================

import os
import csv
from typing import List
from config.config import (
    FLIGHTS_CSV, AIRCRAFT_CSV, GATES_CSV,
    STAFF_CSV, FUEL_CSV, MAINTENANCE_CSV
)


def _get_existing_ids(filepath: str, id_field: str) -> List[str]:
    """Read existing IDs from a CSV file."""
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return [row[id_field] for row in reader if id_field in row]
    except Exception:
        return []


def _next_id(prefix: str, existing: List[str], zero_pad: int = 3) -> str:
    """Generate next sequential ID with given prefix."""
    nums = []
    for eid in existing:
        if eid.startswith(prefix):
            try:
                nums.append(int(eid[len(prefix):]))
            except ValueError:
                pass
    next_num = (max(nums) + 1) if nums else 1
    return f"{prefix}{str(next_num).zfill(zero_pad)}"


def generate_flight_id() -> str:
    existing = _get_existing_ids(FLIGHTS_CSV, "flight_id")
    return _next_id("FL", existing, 3)


def generate_aircraft_id() -> str:
    existing = _get_existing_ids(AIRCRAFT_CSV, "aircraft_id")
    return _next_id("AC", existing, 3)


def generate_staff_id() -> str:
    existing = _get_existing_ids(STAFF_CSV, "staff_id")
    return _next_id("ST", existing, 3)


def generate_fuel_id() -> str:
    existing = _get_existing_ids(FUEL_CSV, "fuel_id")
    return _next_id("FU", existing, 4)


def generate_maintenance_id() -> str:
    existing = _get_existing_ids(MAINTENANCE_CSV, "log_id")
    return _next_id("MX", existing, 4)


def generate_gate_id(terminal: str, gate_number: str) -> str:
    """Gate IDs are derived: Terminal A Gate 3 → GT-A3"""
    terminal_code = terminal.replace("Terminal ", "").strip()
    return f"GT-{terminal_code}{gate_number}"
