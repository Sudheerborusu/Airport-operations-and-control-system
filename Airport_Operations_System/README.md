# Airport Operations Control System

A professional-grade, terminal-based Airport Operations Control System (OCS) built in Python. Simulates the actual software used inside airport operations centres — not a booking system.

---

## Features

| Module | Description |
|---|---|
| ✈ Flight Scheduling | Add, update, search, and cancel flights |
| 🚪 Gate Allocation | Assign gates, view map, manage boarding status |
| 🛬 Runway Management | Assign and release runways with conflict detection |
| ⛽ Fuel Management | Track fuel transactions, view levels, low fuel alerts |
| 👷 Ground Staff | Register staff, assign to flights, manage roles and shifts |
| 🔧 Maintenance | Log maintenance events, mark AOG, complete and track records |
| ⏰ Delay Management | Record delays with cascade warnings |
| 📊 Analytics | Daily OTP, flight volume, airline stats, export to file |

---

## Installation

```bash
# 1. Navigate to project folder
cd Airport_Operations_System

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the system
python main.py
```

---

## First Run

When you launch for the first time, select **[9] Load Sample Data** from the main menu.  
This seeds:
- 5 aircraft (Boeing 737, A320, 787, A380, ATR-72)
- 7 flights (mix of Scheduled, Delayed, Arrived, Cancelled)
- 15 ground staff across all roles
- 10 gates across Terminal A & Terminal B
- 3 runways
- Fuel transactions and maintenance logs

---

## Folder Structure

```
Airport_Operations_System/
├── main.py              # Entry point
├── menu.py              # Interactive CLI menu
├── requirements.txt
├── config/config.py     # System configuration
├── data/                # CSV storage (auto-created)
│   └── seed.py          # Sample data seeder
├── models/              # Data classes
├── modules/             # Business logic
└── utils/               # Helpers, validators, ID generators
```

---

## Key Concepts

- **AOG (Aircraft on Ground)**: Aircraft grounded for serious maintenance — automatically excluded from all scheduling.
- **Cascade Delay Warning**: When a flight is delayed, the system checks if the same aircraft is scheduled for another flight soon and warns operators.
- **OTP (On-Time Performance)**: Industry KPI — % of completed flights that departed/arrived on time.
- **Gate Conflict Prevention**: System prevents two flights from being assigned the same gate simultaneously.

---

## Data Storage

All data is stored locally as CSV files in the `data/` directory. No database required.

| File | Contents |
|---|---|
| `flights.csv` | All scheduled flights |
| `aircraft.csv` | Aircraft registry |
| `gates.csv` | Gate assignments |
| `staff.csv` | Ground staff records |
| `fuel.csv` | Fuel transactions |
| `maintenance.csv` | Maintenance logs |
| `runways.csv` | Runway status |

---

## Logs

Operations are automatically logged to `logs/airport.log`.  
Daily reports can be exported to `logs/report_YYYY-MM-DD.txt`.
