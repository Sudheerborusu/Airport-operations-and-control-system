# =============================================================================
# modules/fuel_manager.py — Fuel Tracking & Alerts
# =============================================================================

import logging
from datetime import datetime
from typing import List

from config.config import (
    FUEL_CSV, FUEL_TYPES, FUEL_LOW_THRESHOLD_L,
    DEFAULT_FUEL_COST, DATETIME_FORMAT
)
from models.fuel import FuelRecord
from utils.csv_handler import read_all, write_all, append_row
from utils.id_generator import generate_fuel_id
from utils.helper import (
    console, print_success, print_error, print_warning, print_info,
    section_header, format_datetime, format_currency, print_table,
    pause, fuel_bar
)
from utils.validator import validate_positive_float, prompt_valid, prompt_choice

logger = logging.getLogger("airport")

FIELDNAMES = [
    "fuel_id", "aircraft_id", "timestamp", "liters_added",
    "fuel_type", "technician_id", "cost_per_liter", "total_cost", "notes"
]


def _load_all() -> List[FuelRecord]:
    return [FuelRecord.from_csv_row(r) for r in read_all(FUEL_CSV)]


def _save_all(records: List[FuelRecord]):
    write_all(FUEL_CSV, [r.to_csv_row() for r in records], FIELDNAMES)


# ── Log Fuel Transaction ──────────────────────────────────────────────────────

def log_fuel_transaction():
    section_header("⛽  Log Fuel Transaction")

    from modules.aircraft_manager import _load_all as load_aircraft, _save_all as save_aircraft
    aircraft_list = load_aircraft()
    if not aircraft_list:
        print_error("No aircraft registered.")
        pause()
        return

    rows = [(a.aircraft_id, a.registration, a.aircraft_type,
             f"{a.current_fuel_liters:,.0f} L", f"{a.fuel_capacity_liters:,.0f} L",
             fuel_bar(a.fuel_pct, 12))
            for a in aircraft_list]
    print_table("Aircraft Fuel Status", [
        ("ID","cyan"), ("Reg","white"), ("Type","white"),
        ("Current","green"), ("Capacity","dim"), ("Level","white")
    ], rows)

    ac_ids = [a.aircraft_id for a in aircraft_list]
    aircraft_id = prompt_valid(
        "\n  Aircraft ID: ",
        lambda v: v.upper() in ac_ids,
        f"Choose from: {', '.join(ac_ids)}"
    ).upper()

    # Get aircraft object
    aircraft = next((a for a in aircraft_list if a.aircraft_id == aircraft_id), None)
    max_refuel = aircraft.fuel_capacity_liters - aircraft.current_fuel_liters
    console.print(f"  [dim]Max refuel: {max_refuel:,.0f} L[/dim]")

    liters = prompt_valid(
        "  Liters to add: ",
        validate_positive_float,
        "Enter a valid positive number"
    )
    liters = float(liters)

    if liters > max_refuel:
        print_warning(f"Adding {liters:,.0f}L would overflow tank (max: {max_refuel:,.0f}L). Capping.")
        liters = max_refuel

    fuel_type    = prompt_choice("  Fuel type: ", FUEL_TYPES)
    tech_id      = input("  Technician ID (staff): ").strip().upper()
    cost_inp     = input(f"  Cost per liter [default ₹{DEFAULT_FUEL_COST}]: ").strip()
    cost_per_l   = float(cost_inp) if cost_inp else DEFAULT_FUEL_COST
    notes        = input("  Notes (optional): ").strip()

    fuid = generate_fuel_id()
    now  = datetime.now().strftime(DATETIME_FORMAT)
    record = FuelRecord(
        fuel_id         = fuid,
        aircraft_id     = aircraft_id,
        timestamp       = now,
        liters_added    = liters,
        fuel_type       = fuel_type,
        technician_id   = tech_id,
        cost_per_liter  = cost_per_l,
        notes           = notes,
    )
    append_row(FUEL_CSV, record.to_csv_row(), FIELDNAMES)

    # Update aircraft fuel level
    aircraft.current_fuel_liters = min(
        aircraft.fuel_capacity_liters,
        aircraft.current_fuel_liters + liters
    )
    save_aircraft(aircraft_list)

    logger.info(f"Fuel: {liters}L {fuel_type} → {aircraft_id} by {tech_id}. Total cost: {record.total_cost}")
    print_success(f"Fueled {liters:,.0f}L to {aircraft_id}. Cost: {format_currency(record.total_cost)}")
    pause()


# ── View Fuel History ─────────────────────────────────────────────────────────

def view_fuel_history():
    section_header("⛽  Fuel Transaction History")
    records = _load_all()
    if not records:
        print_info("No fuel records found.")
        pause()
        return

    aircraft_id = input("  Filter by Aircraft ID (leave blank for all): ").strip().upper()
    if aircraft_id:
        records = [r for r in records if r.aircraft_id == aircraft_id]

    rows = [(
        r.fuel_id,
        r.aircraft_id,
        format_datetime(r.timestamp),
        f"{r.liters_added:,.0f} L",
        r.fuel_type,
        r.technician_id or "—",
        format_currency(r.cost_per_liter),
        format_currency(r.total_cost),
        r.notes or "—",
    ) for r in sorted(records, key=lambda x: x.timestamp, reverse=True)]

    print_table("Fuel History", [
        ("ID","cyan"), ("Aircraft","white"), ("Timestamp","white"),
        ("Liters","green"), ("Type","white"), ("Tech","dim"),
        ("₹/L","yellow"), ("Total","bold green"), ("Notes","dim")
    ], rows)
    pause()


# ── View Current Fuel Levels ──────────────────────────────────────────────────

def view_fuel_levels():
    section_header("⛽  Current Fuel Levels")
    from modules.aircraft_manager import _load_all as load_aircraft
    aircraft_list = load_aircraft()
    if not aircraft_list:
        print_info("No aircraft registered.")
        pause()
        return

    rows = []
    for a in aircraft_list:
        alert = "[bold red] ⚠ LOW[/bold red]" if a.current_fuel_liters < FUEL_LOW_THRESHOLD_L else ""
        rows.append((
            a.aircraft_id,
            a.registration,
            a.aircraft_type,
            f"{a.current_fuel_liters:,.0f} L",
            f"{a.fuel_capacity_liters:,.0f} L",
            fuel_bar(a.fuel_pct, 15),
        ))
        if a.current_fuel_liters < FUEL_LOW_THRESHOLD_L:
            console.print(f"  [bold red]⚠  LOW FUEL ALERT: {a.aircraft_id} ({a.registration}) — "
                          f"{a.current_fuel_liters:,.0f}L remaining![/bold red]")

    print_table("Fuel Levels", [
        ("ID","cyan"), ("Reg","white"), ("Type","white"),
        ("Current","green"), ("Capacity","dim"), ("Level","white")
    ], rows)
    pause()


# ── Daily Fuel Report ─────────────────────────────────────────────────────────

def daily_fuel_report():
    section_header("⛽  Daily Fuel Report")
    date_str = input("  Date (YYYY-MM-DD) [Enter for today]: ").strip()
    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

    records = [r for r in _load_all() if r.timestamp.startswith(date_str)]
    if not records:
        print_info(f"No fuel records for {date_str}.")
        pause()
        return

    total_liters  = sum(r.liters_added for r in records)
    total_cost    = sum(r.total_cost   for r in records)
    by_type: dict = {}
    for r in records:
        by_type[r.fuel_type] = by_type.get(r.fuel_type, 0) + r.liters_added

    console.print(f"\n  [bold cyan]Fuel Report — {date_str}[/bold cyan]")
    console.print(f"  Transactions:    {len(records)}")
    console.print(f"  Total Fuel:      [bold green]{total_liters:,.0f} L[/bold green]")
    console.print(f"  Total Cost:      [bold green]{format_currency(total_cost)}[/bold green]")
    console.print("\n  [bold cyan]By Fuel Type:[/bold cyan]")
    for ft, lt in by_type.items():
        console.print(f"    {ft:<10} {lt:,.0f} L")
    pause()


# ── Check Low Fuel Alerts ─────────────────────────────────────────────────────

def check_low_fuel_alerts():
    section_header("⛽  Fuel Alerts")
    from modules.aircraft_manager import _load_all as load_aircraft
    aircraft_list = load_aircraft()
    low = [a for a in aircraft_list if a.current_fuel_liters < FUEL_LOW_THRESHOLD_L]
    if not low:
        print_success("All aircraft fuel levels are adequate.")
    else:
        for a in low:
            print_warning(
                f"{a.aircraft_id} ({a.registration}): {a.current_fuel_liters:,.0f}L "
                f"— below threshold of {FUEL_LOW_THRESHOLD_L:,}L!"
            )
    pause()


# ── Menu ──────────────────────────────────────────────────────────────────────

def fuel_menu():
    while True:
        console.clear()
        section_header("⛽  Fuel Management")
        console.print("""
  [bold cyan][1][/bold cyan] Log Fuel Transaction
  [bold cyan][2][/bold cyan] View Fuel History
  [bold cyan][3][/bold cyan] View Current Fuel Levels
  [bold cyan][4][/bold cyan] Daily Fuel Report
  [bold cyan][5][/bold cyan] Check Low Fuel Alerts
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": log_fuel_transaction()
        elif choice == "2": view_fuel_history()
        elif choice == "3": view_fuel_levels()
        elif choice == "4": daily_fuel_report()
        elif choice == "5": check_low_fuel_alerts()
        elif choice == "0": break
