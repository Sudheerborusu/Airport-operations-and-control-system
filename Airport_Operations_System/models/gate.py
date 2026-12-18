# =============================================================================
# models/gate.py — Gate Data Model
# =============================================================================

from dataclasses import dataclass


@dataclass
class Gate:
    """Represents an airport gate."""

    gate_id:            str
    terminal:           str
    gate_number:        str
    status:             str = "FREE"       # FREE / OCCUPIED / MAINTENANCE / CLOSED
    current_flight_id:  str = ""
    capacity:           int = 200
    has_jetbridge:      bool = True
    notes:              str = ""

    def to_csv_row(self) -> dict:
        return {
            "gate_id":          self.gate_id,
            "terminal":         self.terminal,
            "gate_number":      self.gate_number,
            "status":           self.status,
            "current_flight_id": self.current_flight_id,
            "capacity":         self.capacity,
            "has_jetbridge":    str(self.has_jetbridge),
            "notes":            self.notes,
        }

    @classmethod
    def from_csv_row(cls, row: dict) -> "Gate":
        return cls(
            gate_id             = row["gate_id"],
            terminal            = row["terminal"],
            gate_number         = row["gate_number"],
            status              = row.get("status", "FREE"),
            current_flight_id   = row.get("current_flight_id", ""),
            capacity            = int(row.get("capacity", 200)),
            has_jetbridge       = row.get("has_jetbridge", "True").lower() == "true",
            notes               = row.get("notes", ""),
        )

    @property
    def is_free(self) -> bool:
        return self.status == "FREE"
