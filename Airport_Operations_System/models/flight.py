# =============================================================================
# models/flight.py — Flight Data Model
# =============================================================================

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Flight:
    """Represents a scheduled flight at the airport."""

    flight_id:          str
    aircraft_id:        str
    origin:             str
    destination:        str
    scheduled_time:     str              # Format: "YYYY-MM-DD HH:MM"
    flight_type:        str              # "DEPARTURE" or "ARRIVAL"
    status:             str = "SCHEDULED"
    gate_id:            str = ""
    runway_id:          str = ""
    actual_time:        str = ""
    delay_minutes:      int = 0
    delay_reason:       str = ""
    passenger_count:    int = 0
    max_capacity:       int = 180
    boarding_status:    str = "NOT_STARTED"   # NOT_STARTED / IN_PROGRESS / COMPLETE
    airline:            str = ""
    flight_number:      str = ""
    staff_assigned:     List[str] = field(default_factory=list)
    notes:              str = ""

    def to_csv_row(self) -> dict:
        return {
            "flight_id":        self.flight_id,
            "aircraft_id":      self.aircraft_id,
            "flight_number":    self.flight_number,
            "airline":          self.airline,
            "origin":           self.origin,
            "destination":      self.destination,
            "flight_type":      self.flight_type,
            "scheduled_time":   self.scheduled_time,
            "actual_time":      self.actual_time,
            "delay_minutes":    self.delay_minutes,
            "delay_reason":     self.delay_reason,
            "status":           self.status,
            "gate_id":          self.gate_id,
            "runway_id":        self.runway_id,
            "passenger_count":  self.passenger_count,
            "max_capacity":     self.max_capacity,
            "boarding_status":  self.boarding_status,
            "staff_assigned":   "|".join(self.staff_assigned),
            "notes":            self.notes,
        }

    @classmethod
    def from_csv_row(cls, row: dict) -> "Flight":
        staff = row.get("staff_assigned", "")
        return cls(
            flight_id       = row["flight_id"],
            aircraft_id     = row["aircraft_id"],
            flight_number   = row.get("flight_number", ""),
            airline         = row.get("airline", ""),
            origin          = row["origin"],
            destination     = row["destination"],
            flight_type     = row.get("flight_type", "DEPARTURE"),
            scheduled_time  = row["scheduled_time"],
            actual_time     = row.get("actual_time", ""),
            delay_minutes   = int(row.get("delay_minutes", 0)),
            delay_reason    = row.get("delay_reason", ""),
            status          = row.get("status", "SCHEDULED"),
            gate_id         = row.get("gate_id", ""),
            runway_id       = row.get("runway_id", ""),
            passenger_count = int(row.get("passenger_count", 0)),
            max_capacity    = int(row.get("max_capacity", 180)),
            boarding_status = row.get("boarding_status", "NOT_STARTED"),
            staff_assigned  = staff.split("|") if staff else [],
            notes           = row.get("notes", ""),
        )

    @property
    def is_delayed(self) -> bool:
        return self.delay_minutes > 0

    @property
    def occupancy_pct(self) -> float:
        if self.max_capacity == 0:
            return 0.0
        return round((self.passenger_count / self.max_capacity) * 100, 1)
