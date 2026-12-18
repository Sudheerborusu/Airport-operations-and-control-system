# =============================================================================
# modules/report_manager.py — Daily Airport Analytics & Reports
# =============================================================================

import logging
import os
from datetime import datetime
from typing import List

from config.config import (
    AIRPORT_NAME, AIRPORT_CODE, LOGS_DIR, DATETIME_FORMAT
)
from utils.helper import (
    console, print_success, print_error, print_info,
    section_header, format_currency, print_table, pause
)

logger = logging.getLogger("airport")


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _load_flights(date_str: str = None) -> list:
    from modules.flight_manager import _load_all
    flights = _load_all()
    if date_str:
        flights = [f for f in flights if f.scheduled_time.startswith(date_str)]
    return flights


def _load_aircraft() -> list:
    from modules.aircraft_manager import _load_all
    return _load_all()


def _load_staff() -> list:
    from modules.staff_manager import _load_all
    return _load_all()


def _load_fuel(date_str: str = None) -> list:
    from modules.fuel_manager import _load_all
    records = _load_all()
    if date_str:
        records = [r for r in records if r.timestamp.startswith(date_str)]
    return records


def _load_maintenance() -> list:
    from modules.maintenance_manager import _load_all
    return _load_all()


def _load_gates() -> list:
    from modules.gate_manager import _load_all
    return _load_all()


# ── Daily Summary Dashboard ────────────────────────────────────────────────────

def daily_summary():
    section_header("📊  Daily Airport Analytics")
    date_str = input("  Date (YYYY-MM-DD) [Enter for today]: ").strip()
    if not date_str:
        date_str = _today()

    flights     = _load_flights(date_str)
    fuel_records= _load_fuel(date_str)
    aircraft    = _load_aircraft()
    staff       = _load_staff()
    gates       = _load_gates()
    maintenance = [m for m in _load_maintenance() if m.start_time.startswith(date_str)]

    # ── Flight Stats
    total       = len(flights)
    scheduled   = sum(1 for f in flights if f.status == "SCHEDULED")
    departed    = sum(1 for f in flights if f.status == "DEPARTED")
    arrived     = sum(1 for f in flights if f.status == "ARRIVED")
    delayed     = sum(1 for f in flights if f.status == "DELAYED" or f.delay_minutes > 0)
    cancelled   = sum(1 for f in flights if f.status == "CANCELLED")
    boarding    = sum(1 for f in flights if f.status == "BOARDING")
    completed   = departed + arrived
    otp         = round((completed / total * 100), 1) if total > 0 else 0.0
    total_pax   = sum(f.passenger_count for f in flights)
    avg_delay   = round(sum(f.delay_minutes for f in flights if f.delay_minutes > 0)
                        / max(delayed, 1), 1)

    # ── Fuel Stats
    total_fuel  = sum(r.liters_added for r in fuel_records)
    total_fuel_cost = sum(r.total_cost for r in fuel_records)

    # ── Gate Stats
    occupied    = sum(1 for g in gates if g.status == "OCCUPIED")
    gate_util   = round((occupied / len(gates) * 100), 1) if gates else 0.0

    # ── Staff Stats
    assigned_staff = sum(1 for s in staff if s.status == "ASSIGNED")

    # ── Aircraft Stats
    available_ac = sum(1 for a in aircraft if a.status == "AVAILABLE")
    aog_ac       = sum(1 for a in aircraft if a.status == "AOG")
    in_flight_ac = sum(1 for a in aircraft if a.status == "IN_FLIGHT")

    # ─── Print Report ──────────────────────────────────────────────────────────
    console.print(f"\n  [bold cyan]{'═'*56}[/bold cyan]")
    console.print(f"  [bold white]  {AIRPORT_NAME} ({AIRPORT_CODE})[/bold white]")
    console.print(f"  [bold white]  Daily Operations Report — {date_str}[/bold white]")
    console.print(f"  [bold cyan]{'═'*56}[/bold cyan]\n")

    # Flights
    console.print("  [bold magenta]✈  FLIGHT OPERATIONS[/bold magenta]")
    console.print(f"  {'Total Flights:':<28} [bold]{total}[/bold]")
    console.print(f"  {'Scheduled:':<28} [cyan]{scheduled}[/cyan]")
    console.print(f"  {'Boarding:':<28} [yellow]{boarding}[/yellow]")
    console.print(f"  {'Departed + Arrived:':<28} [green]{completed}[/green]")
    console.print(f"  {'Delayed:':<28} [orange3]{delayed}[/orange3]")
    console.print(f"  {'Cancelled:':<28} [red]{cancelled}[/red]")
    console.print(f"  {'Avg Delay (delayed flights):':<28} [orange3]{avg_delay} min[/orange3]")
    otp_color = "green" if otp >= 80 else "orange3" if otp >= 60 else "red"
    console.print(f"  {'On-Time Performance (OTP):':<28} [{otp_color}]{otp}%[/{otp_color}]")
    console.print(f"  {'Total Passengers:':<28} [bold green]{total_pax:,}[/bold green]")

    # Gates
    console.print(f"\n  [bold magenta]🚪  GATE OPERATIONS[/bold magenta]")
    console.print(f"  {'Total Gates:':<28} [bold]{len(gates)}[/bold]")
    console.print(f"  {'Currently Occupied:':<28} [yellow]{occupied}[/yellow]")
    console.print(f"  {'Gate Utilization:':<28} [cyan]{gate_util}%[/cyan]")

    # Aircraft
    console.print(f"\n  [bold magenta]🛩  AIRCRAFT STATUS[/bold magenta]")
    console.print(f"  {'Total Registered:':<28} [bold]{len(aircraft)}[/bold]")
    console.print(f"  {'Available:':<28} [green]{available_ac}[/green]")
    console.print(f"  {'In-Flight:':<28} [cyan]{in_flight_ac}[/cyan]")
    console.print(f"  {'AOG:':<28} [red]{aog_ac}[/red]")

    # Fuel
    console.print(f"\n  [bold magenta]⛽  FUEL OPERATIONS[/bold magenta]")
    console.print(f"  {'Transactions:':<28} [bold]{len(fuel_records)}[/bold]")
    console.print(f"  {'Total Fuel Supplied:':<28} [green]{total_fuel:,.0f} L[/green]")
    console.print(f"  {'Total Fuel Cost:':<28} [green]{format_currency(total_fuel_cost)}[/green]")

    # Staff
    console.print(f"\n  [bold magenta]👷  STAFF OPERATIONS[/bold magenta]")
    console.print(f"  {'Total Staff:':<28} [bold]{len(staff)}[/bold]")
    console.print(f"  {'Currently Assigned:':<28} [yellow]{assigned_staff}[/yellow]")

    # Maintenance
    console.print(f"\n  [bold magenta]🔧  MAINTENANCE[/bold magenta]")
    console.print(f"  {'Events Today:':<28} [bold]{len(maintenance)}[/bold]")
    aog_count = sum(1 for m in maintenance if m.maintenance_type == "AOG")
    console.print(f"  {'AOG Events:':<28} [red]{aog_count}[/red]")

    console.print(f"\n  [bold cyan]{'═'*56}[/bold cyan]\n")
    pause()


# ── OTP Report ────────────────────────────────────────────────────────────────

def otp_report():
    section_header("📊  On-Time Performance Report")
    date_str = input("  Date (YYYY-MM-DD) [Enter for today]: ").strip() or _today()
    flights  = _load_flights(date_str)

    if not flights:
        print_info(f"No flights on {date_str}.")
        pause()
        return

    completed = [f for f in flights if f.status in ("DEPARTED", "ARRIVED")]
    on_time   = [f for f in completed if f.delay_minutes == 0]
    delayed   = [f for f in flights if f.delay_minutes > 0]

    otp = round(len(on_time) / len(completed) * 100, 1) if completed else 0.0
    color = "green" if otp >= 80 else "orange3" if otp >= 60 else "red"

    console.print(f"\n  OTP: [{color}]{otp}%[/{color}] ({len(on_time)} on-time / {len(completed)} completed)")

    if delayed:
        console.print("\n  [bold orange3]Delayed Flights:[/bold orange3]")
        rows = [(f.flight_id, f.flight_number or "—", f"{f.origin}→{f.destination}",
                 f"+{f.delay_minutes}m", f.delay_reason or "—")
                for f in sorted(delayed, key=lambda x: -x.delay_minutes)]
        print_table("Delays", [
            ("ID","cyan"), ("Flight#","white"), ("Route","white"),
            ("Delay","orange3"), ("Reason","red")
        ], rows)
    pause()


# ── Flight Volume Report ──────────────────────────────────────────────────────

def flight_volume_report():
    section_header("📊  Flight Volume by Airline")
    flights = _load_flights()

    by_airline: dict = {}
    for f in flights:
        al = f.airline or "Unknown"
        by_airline.setdefault(al, {"total": 0, "delayed": 0, "pax": 0})
        by_airline[al]["total"]  += 1
        by_airline[al]["delayed"]+= 1 if f.delay_minutes > 0 else 0
        by_airline[al]["pax"]    += f.passenger_count

    rows = [(al, str(v["total"]), str(v["delayed"]), f'{v["pax"]:,}')
            for al, v in sorted(by_airline.items(), key=lambda x: -x[1]["total"])]
    print_table("Airline Statistics", [
        ("Airline","cyan"), ("Flights","green"), ("Delayed","orange3"), ("Passengers","white")
    ], rows)
    pause()


# ── Export Report ─────────────────────────────────────────────────────────────

def export_report():
    section_header("📊  Export Daily Report")
    date_str = input("  Date (YYYY-MM-DD) [Enter for today]: ").strip() or _today()

    flights     = _load_flights(date_str)
    fuel_records= _load_fuel(date_str)
    aircraft    = _load_aircraft()
    staff       = _load_staff()
    gates       = _load_gates()

    total     = len(flights)
    delayed   = sum(1 for f in flights if f.delay_minutes > 0)
    cancelled = sum(1 for f in flights if f.status == "CANCELLED")
    completed = sum(1 for f in flights if f.status in ("DEPARTED", "ARRIVED"))
    otp       = round(completed / total * 100, 1) if total > 0 else 0
    total_pax = sum(f.passenger_count for f in flights)
    total_fuel= sum(r.liters_added for r in fuel_records)
    fuel_cost = sum(r.total_cost for r in fuel_records)

    os.makedirs(LOGS_DIR, exist_ok=True)
    filename = os.path.join(LOGS_DIR, f"report_{date_str}.txt")

    lines = [
        f"{'='*60}",
        f"  {AIRPORT_NAME} ({AIRPORT_CODE})",
        f"  Daily Operations Report — {date_str}",
        f"{'='*60}",
        f"",
        f"FLIGHT OPERATIONS",
        f"  Total Flights:           {total}",
        f"  Completed:               {completed}",
        f"  Delayed:                 {delayed}",
        f"  Cancelled:               {cancelled}",
        f"  On-Time Performance:     {otp}%",
        f"  Total Passengers:        {total_pax:,}",
        f"",
        f"FUEL OPERATIONS",
        f"  Transactions:            {len(fuel_records)}",
        f"  Total Fuel:              {total_fuel:,.0f} L",
        f"  Total Cost:              ₹{fuel_cost:,.2f}",
        f"",
        f"AIRCRAFT STATUS",
        f"  Registered:              {len(aircraft)}",
        f"  Available:               {sum(1 for a in aircraft if a.status == 'AVAILABLE')}",
        f"  AOG:                     {sum(1 for a in aircraft if a.status == 'AOG')}",
        f"",
        f"GATES",
        f"  Total:                   {len(gates)}",
        f"  Occupied:                {sum(1 for g in gates if g.status == 'OCCUPIED')}",
        f"",
        f"STAFF",
        f"  Total:                   {len(staff)}",
        f"  Assigned:                {sum(1 for s in staff if s.status == 'ASSIGNED')}",
        f"",
        f"{'='*60}",
        f"  Generated: {datetime.now().strftime(DATETIME_FORMAT)}",
        f"{'='*60}",
    ]

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info(f"Report exported: {filename}")
    print_success(f"Report saved to: {filename}")
    pause()


# ── Menu ──────────────────────────────────────────────────────────────────────

def report_menu():
    while True:
        console.clear()
        section_header("📊  Daily Analytics & Reports")
        console.print("""
  [bold cyan][1][/bold cyan] Daily Operations Summary
  [bold cyan][2][/bold cyan] On-Time Performance (OTP) Report
  [bold cyan][3][/bold cyan] Flight Volume by Airline
  [bold cyan][4][/bold cyan] Export Report to File
  [bold red][0][/bold red] Back to Main Menu
""")
        choice = input("  Select option: ").strip()
        if   choice == "1": daily_summary()
        elif choice == "2": otp_report()
        elif choice == "3": flight_volume_report()
        elif choice == "4": export_report()
        elif choice == "0": break
