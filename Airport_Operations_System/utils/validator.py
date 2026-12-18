# =============================================================================
# utils/validator.py — Input Validation Utilities
# =============================================================================

import re
from datetime import datetime
from config.config import DATETIME_FORMAT, TIME_FORMAT


def validate_datetime(value: str) -> bool:
    """Validate 'YYYY-MM-DD HH:MM' format."""
    try:
        datetime.strptime(value.strip(), DATETIME_FORMAT)
        return True
    except ValueError:
        return False


def validate_time(value: str) -> bool:
    """Validate 'HH:MM' format."""
    try:
        datetime.strptime(value.strip(), TIME_FORMAT)
        return True
    except ValueError:
        return False


def validate_date(value: str) -> bool:
    """Validate 'YYYY-MM-DD' format."""
    try:
        datetime.strptime(value.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_positive_int(value: str) -> bool:
    """Validate string is a positive integer."""
    try:
        return int(value) >= 0
    except ValueError:
        return False


def validate_positive_float(value: str) -> bool:
    """Validate string is a positive float."""
    try:
        return float(value) >= 0
    except ValueError:
        return False


def validate_phone(value: str) -> bool:
    """Basic phone number validation."""
    cleaned = re.sub(r"[\s\-\+\(\)]", "", value)
    return cleaned.isdigit() and 7 <= len(cleaned) <= 15


def validate_registration(value: str) -> bool:
    """Aircraft registration format: 2-3 letters, dash, 2-5 letters."""
    pattern = r"^[A-Z]{1,3}-[A-Z]{2,5}$"
    return bool(re.match(pattern, value.upper()))


def validate_choice(value: str, choices: list) -> bool:
    """Validate value is within a list of valid choices."""
    return value.strip().upper() in [c.upper() for c in choices]


def prompt_valid(prompt_text: str, validator_fn, error_msg: str, allow_empty: bool = False) -> str:
    """Loop until the user provides a valid input."""
    while True:
        value = input(prompt_text).strip()
        if allow_empty and value == "":
            return value
        if validator_fn(value):
            return value
        print(f"  ⚠  {error_msg}")


def prompt_choice(prompt_text: str, choices: list, show_choices: bool = True) -> str:
    """Prompt user to select from a list of choices."""
    if show_choices:
        for i, c in enumerate(choices, 1):
            print(f"  [{i}] {c}")
    while True:
        val = input(prompt_text).strip()
        if val.isdigit() and 1 <= int(val) <= len(choices):
            return choices[int(val) - 1]
        # Also accept direct string match
        if val.upper() in [c.upper() for c in choices]:
            return val.upper()
        print(f"  ⚠  Please enter a number between 1 and {len(choices)}")
