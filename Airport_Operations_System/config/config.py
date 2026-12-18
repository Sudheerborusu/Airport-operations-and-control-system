# =============================================================================
# config/config.py — Airport Operations System Configuration
# =============================================================================

import os
from datetime import datetime

# ── Airport Identity ──────────────────────────────────────────────────────────
AIRPORT_NAME        = "SkyPort International Airport"
AIRPORT_CODE        = "SKP"
AIRPORT_CITY        = "Metropolis"
AIRPORT_TIMEZONE    = "Asia/Kolkata"
SYSTEM_VERSION      = "1.0.0"

# ── Directory Paths ───────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR        = os.path.join(BASE_DIR, "data")
LOGS_DIR        = os.path.join(BASE_DIR, "logs")
CONFIG_DIR      = os.path.join(BASE_DIR, "config")

# ── Data File Paths ───────────────────────────────────────────────────────────
FLIGHTS_CSV     = os.path.join(DATA_DIR, "flights.csv")
AIRCRAFT_CSV    = os.path.join(DATA_DIR, "aircraft.csv")
GATES_CSV       = os.path.join(DATA_DIR, "gates.csv")
STAFF_CSV       = os.path.join(DATA_DIR, "staff.csv")
FUEL_CSV        = os.path.join(DATA_DIR, "fuel.csv")
MAINTENANCE_CSV = os.path.join(DATA_DIR, "maintenance.csv")
RUNWAYS_CSV     = os.path.join(DATA_DIR, "runways.csv")

# ── Log File ──────────────────────────────────────────────────────────────────
LOG_FILE        = os.path.join(LOGS_DIR, "airport.log")

# ── Runway Configuration ──────────────────────────────────────────────────────
RUNWAYS = [
    {"id": "RW-01", "name": "Runway 01/19", "length_m": 3800, "surface": "Asphalt"},
    {"id": "RW-02", "name": "Runway 09/27", "length_m": 3200, "surface": "Concrete"},
    {"id": "RW-03", "name": "Runway 14/32", "length_m": 2800, "surface": "Asphalt"},
]

# ── Gate Configuration ────────────────────────────────────────────────────────
TERMINALS = ["Terminal A", "Terminal B"]
GATES_PER_TERMINAL = 5

# ── Fuel Configuration ────────────────────────────────────────────────────────
FUEL_TYPES              = ["Jet-A", "Avgas", "SAF"]          # SAF = Sustainable Aviation Fuel
FUEL_LOW_THRESHOLD_L    = 5000                                # Alert below 5000 liters
DEFAULT_FUEL_COST       = 85.50                               # Per liter (INR)

# ── Flight Status Codes ───────────────────────────────────────────────────────
FLIGHT_STATUS = {
    "SCH": "SCHEDULED",
    "BRD": "BOARDING",
    "DEP": "DEPARTED",
    "ARR": "ARRIVED",
    "DEL": "DELAYED",
    "CAN": "CANCELLED",
    "HLD": "ON HOLD",
}

# ── Staff Roles ───────────────────────────────────────────────────────────────
STAFF_ROLES = [
    "MARSHAL",
    "REFUELER",
    "CLEANER",
    "SECURITY",
    "BAGGAGE_HANDLER",
    "MAINTENANCE_TECH",
    "GATE_AGENT",
]

# ── Maintenance Types ─────────────────────────────────────────────────────────
MAINTENANCE_TYPES = [
    "ROUTINE_CHECK",
    "ENGINE_INSPECTION",
    "AVIONICS_CHECK",
    "HYDRAULICS",
    "UNSCHEDULED",
    "AOG",               # Aircraft on Ground — most critical
]

# ── Delay Reasons ─────────────────────────────────────────────────────────────
DELAY_REASONS = [
    "Technical Issue",
    "Weather Conditions",
    "ATC Restriction",
    "Crew Unavailability",
    "Passenger Related",
    "Fueling Delay",
    "Catering Delay",
    "Connecting Flight",
    "Security Clearance",
    "Other",
]

# ── Aircraft Types ────────────────────────────────────────────────────────────
AIRCRAFT_TYPES = [
    "Boeing 737-800",
    "Boeing 787 Dreamliner",
    "Airbus A320",
    "Airbus A380",
    "Boeing 777-300ER",
    "Airbus A321neo",
    "ATR 72-600",
]

# ── Operational Limits ────────────────────────────────────────────────────────
MAX_PASSENGERS_PER_GATE     = 400
RUNWAY_MIN_GAP_MINUTES       = 5       # Minimum minutes between runway uses
MAX_STAFF_PER_FLIGHT         = 10
MAINTENANCE_DUE_AFTER_HOURS  = 100     # Alert if aircraft hasn't been serviced

# ── Display Settings ──────────────────────────────────────────────────────────
DATE_FORMAT     = "%Y-%m-%d"
TIME_FORMAT     = "%H:%M"
DATETIME_FORMAT = "%Y-%m-%d %H:%M"
TABLE_STYLE     = "bold cyan"
