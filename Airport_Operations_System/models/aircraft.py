# =============================================================================
# models/aircraft.py — Aircraft Data Model
# =============================================================================

from dataclasses import dataclass


@dataclass
class Aircraft:
    """Represents an aircraft in the airport registry."""

    aircraft_id:            str
    registration:           str         # e.g. VT-ANA
    aircraft_type:          str         # e.g. Boeing 737-800
    airline:                str
    capacity:               int
    fuel_capacity_liters:   float
    current_fuel_liters:    float
    status:                 str = "AVAILABLE"   # AVAILABLE / IN_FLIGHT / MAINTENANCE / AOG
    location:               str = "HANGAR"      # Gate ID or HANGAR or IN_FLIGHT
    last_maintenance:       str = ""            # YYYY-MM-DD
    total_flight_hours:     float = 0.0
    notes:                  str = ""

    def to_csv_row(self) -> dict:
        return {
            "aircraft_id":          self.aircraft_id,
            "registration":         self.registration,
            "aircraft_type":        self.aircraft_type,
            "airline":              self.airline,
            "capacity":             self.capacity,
            "fuel_capacity_liters": self.fuel_capacity_liters,
            "current_fuel_liters":  self.current_fuel_liters,
            "status":               self.status,
            "location":             self.location,
            "last_maintenance":     self.last_maintenance,
            "total_flight_hours":   self.total_flight_hours,
            "notes":                self.notes,
        }

    @classmethod
    def from_csv_row(cls, row: dict) -> "Aircraft":
        return cls(
            aircraft_id             = row["aircraft_id"],
            registration            = row["registration"],
            aircraft_type           = row["aircraft_type"],
            airline                 = row["airline"],
            capacity                = int(row.get("capacity", 180)),
            fuel_capacity_liters    = float(row.get("fuel_capacity_liters", 20000)),
            current_fuel_liters     = float(row.get("current_fuel_liters", 0)),
            status                  = row.get("status", "AVAILABLE"),
            location                = row.get("location", "HANGAR"),
            last_maintenance        = row.get("last_maintenance", ""),
            total_flight_hours      = float(row.get("total_flight_hours", 0.0)),
            notes                   = row.get("notes", ""),
        )

    @property
    def fuel_pct(self) -> float:
        if self.fuel_capacity_liters == 0:
            return 0.0
        return round((self.current_fuel_liters / self.fuel_capacity_liters) * 100, 1)

    @property
    def is_available(self) -> bool:
        return self.status == "AVAILABLE"
