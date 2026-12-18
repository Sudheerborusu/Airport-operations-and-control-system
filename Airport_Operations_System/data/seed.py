# =============================================================================
# data/seed.py — Realistic Sample Data Seeder
# =============================================================================

import os
import csv
from datetime import datetime, timedelta
from config.config import (
    DATA_DIR, AIRCRAFT_CSV, FLIGHTS_CSV, STAFF_CSV,
    FUEL_CSV, MAINTENANCE_CSV, DATETIME_FORMAT
)


def _write_csv(filepath: str, fieldnames: list, rows: list):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _today(offset_hours: int = 0, offset_days: int = 0) -> str:
    dt = datetime.now() + timedelta(hours=offset_hours, days=offset_days)
    return dt.strftime(DATETIME_FORMAT)


def seed_aircraft():
    rows = [
        {
            "aircraft_id": "AC001", "registration": "VT-SKA", "aircraft_type": "Boeing 737-800",
            "airline": "SkyAir", "capacity": 162, "fuel_capacity_liters": 26000,
            "current_fuel_liters": 18000, "status": "AVAILABLE", "location": "GT-A1",
            "last_maintenance": "2026-07-28", "total_flight_hours": 4820, "notes": ""
        },
        {
            "aircraft_id": "AC002", "registration": "VT-SKB", "aircraft_type": "Airbus A320",
            "airline": "SkyAir", "capacity": 180, "fuel_capacity_liters": 23600,
            "current_fuel_liters": 4200, "status": "AVAILABLE", "location": "GT-A2",
            "last_maintenance": "2026-07-15", "total_flight_hours": 6110, "notes": "Low fuel"
        },
        {
            "aircraft_id": "AC003", "registration": "VT-INA", "aircraft_type": "Boeing 787 Dreamliner",
            "airline": "IndiaNet", "capacity": 296, "fuel_capacity_liters": 126920,
            "current_fuel_liters": 95000, "status": "AVAILABLE", "location": "GT-B1",
            "last_maintenance": "2026-08-01", "total_flight_hours": 2340, "notes": ""
        },
        {
            "aircraft_id": "AC004", "registration": "VT-INB", "aircraft_type": "Airbus A380",
            "airline": "IndiaNet", "capacity": 555, "fuel_capacity_liters": 320000,
            "current_fuel_liters": 280000, "status": "IN_FLIGHT", "location": "IN_FLIGHT",
            "last_maintenance": "2026-07-20", "total_flight_hours": 8990, "notes": ""
        },
        {
            "aircraft_id": "AC005", "registration": "VT-JTA", "aircraft_type": "ATR 72-600",
            "airline": "JetTrail", "capacity": 70, "fuel_capacity_liters": 6370,
            "current_fuel_liters": 6370, "status": "MAINTENANCE", "location": "HANGAR",
            "last_maintenance": "2026-08-05", "total_flight_hours": 1205, "notes": "Routine inspection"
        },
    ]
    _write_csv(AIRCRAFT_CSV, list(rows[0].keys()), rows)


def seed_flights():
    today = datetime.now().strftime("%Y-%m-%d")
    rows = [
        {
            "flight_id": "FL001", "aircraft_id": "AC001", "flight_number": "SK-201",
            "airline": "SkyAir", "origin": "DEL", "destination": "BOM",
            "flight_type": "DEPARTURE", "scheduled_time": f"{today} 06:30",
            "actual_time": f"{today} 06:45", "delay_minutes": 15,
            "delay_reason": "Technical Issue", "status": "DELAYED", "gate_id": "GT-A1",
            "runway_id": "RW-01", "passenger_count": 148, "max_capacity": 162,
            "boarding_status": "IN_PROGRESS", "staff_assigned": "ST001|ST002", "notes": ""
        },
        {
            "flight_id": "FL002", "aircraft_id": "AC002", "flight_number": "SK-305",
            "airline": "SkyAir", "origin": "BOM", "destination": "SKP",
            "flight_type": "ARRIVAL", "scheduled_time": f"{today} 08:15",
            "actual_time": "", "delay_minutes": 0,
            "delay_reason": "", "status": "SCHEDULED", "gate_id": "GT-A2",
            "runway_id": "RW-02", "passenger_count": 175, "max_capacity": 180,
            "boarding_status": "NOT_STARTED", "staff_assigned": "ST003", "notes": ""
        },
        {
            "flight_id": "FL003", "aircraft_id": "AC003", "flight_number": "IN-780",
            "airline": "IndiaNet", "origin": "SKP", "destination": "DXB",
            "flight_type": "DEPARTURE", "scheduled_time": f"{today} 10:00",
            "actual_time": "", "delay_minutes": 0,
            "delay_reason": "", "status": "SCHEDULED", "gate_id": "GT-B1",
            "runway_id": "", "passenger_count": 240, "max_capacity": 296,
            "boarding_status": "NOT_STARTED", "staff_assigned": "ST004|ST005|ST006", "notes": ""
        },
        {
            "flight_id": "FL004", "aircraft_id": "AC001", "flight_number": "SK-210",
            "airline": "SkyAir", "origin": "SKP", "destination": "HYD",
            "flight_type": "DEPARTURE", "scheduled_time": f"{today} 14:30",
            "actual_time": "", "delay_minutes": 0,
            "delay_reason": "", "status": "SCHEDULED", "gate_id": "",
            "runway_id": "", "passenger_count": 0, "max_capacity": 162,
            "boarding_status": "NOT_STARTED", "staff_assigned": "", "notes": "Gate not assigned yet"
        },
        {
            "flight_id": "FL005", "aircraft_id": "AC002", "flight_number": "SK-422",
            "airline": "SkyAir", "origin": "SKP", "destination": "CCU",
            "flight_type": "DEPARTURE", "scheduled_time": f"{today} 16:45",
            "actual_time": f"{today} 18:00", "delay_minutes": 75,
            "delay_reason": "Weather Conditions", "status": "DELAYED", "gate_id": "GT-A3",
            "runway_id": "", "passenger_count": 162, "max_capacity": 180,
            "boarding_status": "NOT_STARTED", "staff_assigned": "ST007|ST008", "notes": ""
        },
        {
            "flight_id": "FL006", "aircraft_id": "AC003", "flight_number": "IN-100",
            "airline": "IndiaNet", "origin": "LHR", "destination": "SKP",
            "flight_type": "ARRIVAL", "scheduled_time": f"{today} 07:00",
            "actual_time": f"{today} 07:00", "delay_minutes": 0,
            "delay_reason": "", "status": "ARRIVED", "gate_id": "GT-B2",
            "runway_id": "RW-01", "passenger_count": 295, "max_capacity": 296,
            "boarding_status": "COMPLETE", "staff_assigned": "ST009|ST010", "notes": ""
        },
        {
            "flight_id": "FL007", "aircraft_id": "AC001", "flight_number": "JT-55",
            "airline": "JetTrail", "origin": "SKP", "destination": "PNQ",
            "flight_type": "DEPARTURE", "scheduled_time": f"{today} 19:00",
            "actual_time": "", "delay_minutes": 0,
            "delay_reason": "", "status": "CANCELLED", "gate_id": "",
            "runway_id": "", "passenger_count": 45, "max_capacity": 70,
            "boarding_status": "NOT_STARTED", "staff_assigned": "", "notes": "Cancelled due to aircraft AOG"
        },
    ]
    _write_csv(FLIGHTS_CSV, list(rows[0].keys()), rows)


def seed_staff():
    rows = [
        {"staff_id": "ST001", "name": "Arjun Mehta",     "role": "MARSHAL",          "shift_start": "05:00", "shift_end": "13:00", "assigned_flight_id": "FL001", "status": "ASSIGNED",  "phone": "9876543210", "employee_id": "EMP101", "notes": ""},
        {"staff_id": "ST002", "name": "Priya Sharma",    "role": "GATE_AGENT",       "shift_start": "05:00", "shift_end": "13:00", "assigned_flight_id": "FL001", "status": "ASSIGNED",  "phone": "9876543211", "employee_id": "EMP102", "notes": ""},
        {"staff_id": "ST003", "name": "Rohit Kumar",     "role": "BAGGAGE_HANDLER",  "shift_start": "07:00", "shift_end": "15:00", "assigned_flight_id": "FL002", "status": "ASSIGNED",  "phone": "9876543212", "employee_id": "EMP103", "notes": ""},
        {"staff_id": "ST004", "name": "Deepa Nair",      "role": "SECURITY",         "shift_start": "08:00", "shift_end": "16:00", "assigned_flight_id": "FL003", "status": "ASSIGNED",  "phone": "9876543213", "employee_id": "EMP104", "notes": ""},
        {"staff_id": "ST005", "name": "Suresh Pillai",   "role": "GATE_AGENT",       "shift_start": "08:00", "shift_end": "16:00", "assigned_flight_id": "FL003", "status": "ASSIGNED",  "phone": "9876543214", "employee_id": "EMP105", "notes": ""},
        {"staff_id": "ST006", "name": "Kavya Reddy",     "role": "CLEANER",          "shift_start": "08:00", "shift_end": "16:00", "assigned_flight_id": "FL003", "status": "ASSIGNED",  "phone": "9876543215", "employee_id": "EMP106", "notes": ""},
        {"staff_id": "ST007", "name": "Vikram Singh",    "role": "MARSHAL",          "shift_start": "14:00", "shift_end": "22:00", "assigned_flight_id": "FL005", "status": "ASSIGNED",  "phone": "9876543216", "employee_id": "EMP107", "notes": ""},
        {"staff_id": "ST008", "name": "Anjali Gupta",    "role": "BAGGAGE_HANDLER",  "shift_start": "14:00", "shift_end": "22:00", "assigned_flight_id": "FL005", "status": "ASSIGNED",  "phone": "9876543217", "employee_id": "EMP108", "notes": ""},
        {"staff_id": "ST009", "name": "Mohan Das",       "role": "REFUELER",         "shift_start": "05:00", "shift_end": "13:00", "assigned_flight_id": "FL006", "status": "ASSIGNED",  "phone": "9876543218", "employee_id": "EMP109", "notes": ""},
        {"staff_id": "ST010", "name": "Rekha Iyer",      "role": "SECURITY",         "shift_start": "05:00", "shift_end": "13:00", "assigned_flight_id": "FL006", "status": "ASSIGNED",  "phone": "9876543219", "employee_id": "EMP110", "notes": ""},
        {"staff_id": "ST011", "name": "Anil Chavan",     "role": "MAINTENANCE_TECH", "shift_start": "06:00", "shift_end": "14:00", "assigned_flight_id": "",      "status": "AVAILABLE", "phone": "9876543220", "employee_id": "EMP111", "notes": ""},
        {"staff_id": "ST012", "name": "Pooja Verma",     "role": "GATE_AGENT",       "shift_start": "10:00", "shift_end": "18:00", "assigned_flight_id": "",      "status": "AVAILABLE", "phone": "9876543221", "employee_id": "EMP112", "notes": ""},
        {"staff_id": "ST013", "name": "Rahul Joshi",     "role": "CLEANER",          "shift_start": "12:00", "shift_end": "20:00", "assigned_flight_id": "",      "status": "AVAILABLE", "phone": "9876543222", "employee_id": "EMP113", "notes": ""},
        {"staff_id": "ST014", "name": "Meena Krishnan",  "role": "SECURITY",         "shift_start": "22:00", "shift_end": "06:00", "assigned_flight_id": "",      "status": "OFF_DUTY",  "phone": "9876543223", "employee_id": "EMP114", "notes": "Night shift"},
        {"staff_id": "ST015", "name": "Dinesh Rao",      "role": "REFUELER",         "shift_start": "07:00", "shift_end": "15:00", "assigned_flight_id": "",      "status": "AVAILABLE", "phone": "9876543224", "employee_id": "EMP115", "notes": ""},
    ]
    _write_csv(STAFF_CSV, list(rows[0].keys()), rows)


def seed_fuel():
    today = datetime.now().strftime("%Y-%m-%d")
    rows = [
        {"fuel_id": "FU0001", "aircraft_id": "AC001", "timestamp": f"{today} 05:00", "liters_added": 12000, "fuel_type": "Jet-A", "technician_id": "ST015", "cost_per_liter": 85.50, "total_cost": 1026000.0, "notes": "Pre-flight refuel"},
        {"fuel_id": "FU0002", "aircraft_id": "AC002", "timestamp": f"{today} 07:00", "liters_added": 3500,  "fuel_type": "Jet-A", "technician_id": "ST009", "cost_per_liter": 85.50, "total_cost": 299250.0,  "notes": "Partial fill"},
        {"fuel_id": "FU0003", "aircraft_id": "AC003", "timestamp": f"{today} 08:30", "liters_added": 45000, "fuel_type": "Jet-A", "technician_id": "ST015", "cost_per_liter": 85.50, "total_cost": 3847500.0, "notes": "Long-haul fill — DXB flight"},
    ]
    _write_csv(FUEL_CSV, list(rows[0].keys()), rows)


def seed_maintenance():
    today = datetime.now().strftime("%Y-%m-%d")
    rows = [
        {
            "log_id": "MX0001", "aircraft_id": "AC005",
            "maintenance_type": "ROUTINE_CHECK", "technician_id": "ST011",
            "start_time": f"{today} 06:00", "end_time": "",
            "description": "100-hour routine inspection — engines, avionics, hydraulics",
            "parts_replaced": "Air filter, Oil filter", "status": "IN_PROGRESS",
            "cost": 85000, "notes": "ETA: 4 hours"
        },
        {
            "log_id": "MX0002", "aircraft_id": "AC002",
            "maintenance_type": "ENGINE_INSPECTION", "technician_id": "ST011",
            "start_time": f"{datetime.now().strftime('%Y-%m-%d')} 00:00",
            "end_time": f"{datetime.now().strftime('%Y-%m-%d')} 03:00",
            "description": "Engine 1 inspection post-bird strike warning",
            "parts_replaced": "", "status": "COMPLETED",
            "cost": 120000, "notes": "Cleared for flight"
        },
    ]
    _write_csv(MAINTENANCE_CSV, list(rows[0].keys()), rows)


def seed_all():
    """Seed all data files with realistic airport data."""
    from utils.helper import console, print_success, print_warning
    from modules.gate_manager import _init_gates
    from modules.aircraft_manager import _init_runways

    console.print("\n  [bold cyan]>>>  Seeding sample airport data...[/bold cyan]\n")

    seed_aircraft()
    console.print("  ✅ Aircraft registry (5 aircraft)")

    seed_flights()
    console.print("  ✅ Flights (7 flights — mix of statuses)")

    seed_staff()
    console.print("  ✅ Ground staff (15 staff members)")

    seed_fuel()
    console.print("  ✅ Fuel records (3 transactions)")

    seed_maintenance()
    console.print("  ✅ Maintenance logs (2 records)")

    _init_gates()
    console.print("  ✅ Gates (10 gates — 2 terminals)")

    _init_runways()
    console.print("  ✅ Runways (3 runways)")

    console.print("\n  [bold green]✅ Sample data loaded! You can now explore all features.[/bold green]\n")
    input("  Press Enter to continue...")
