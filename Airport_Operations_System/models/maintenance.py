# =============================================================================
# models/maintenance.py — Aircraft Maintenance Log Model
# =============================================================================

from dataclasses import dataclass, field
from typing import List


@dataclass
class MaintenanceLog:
    """Represents a maintenance event for an aircraft."""

    log_id:             str
    aircraft_id:        str
    maintenance_type:   str          # ROUTINE_CHECK / ENGINE_INSPECTION / AOG / etc.
    technician_id:      str
    start_time:         str          # YYYY-MM-DD HH:MM
    end_time:           str = ""     # YYYY-MM-DD HH:MM (empty if ongoing)
    description:        str = ""
    parts_replaced:     str = ""     # Comma-separated list
    status:             str = "IN_PROGRESS"   # IN_PROGRESS / COMPLETED / CANCELLED
    cost:               float = 0.0
    notes:              str = ""

    def to_csv_row(self) -> dict:
        return {
            "log_id":           self.log_id,
            "aircraft_id":      self.aircraft_id,
            "maintenance_type": self.maintenance_type,
            "technician_id":    self.technician_id,
            "start_time":       self.start_time,
            "end_time":         self.end_time,
            "description":      self.description,
            "parts_replaced":   self.parts_replaced,
            "status":           self.status,
            "cost":             self.cost,
            "notes":            self.notes,
        }

    @classmethod
    def from_csv_row(cls, row: dict) -> "MaintenanceLog":
        return cls(
            log_id              = row["log_id"],
            aircraft_id         = row["aircraft_id"],
            maintenance_type    = row.get("maintenance_type", "ROUTINE_CHECK"),
            technician_id       = row.get("technician_id", ""),
            start_time          = row["start_time"],
            end_time            = row.get("end_time", ""),
            description         = row.get("description", ""),
            parts_replaced      = row.get("parts_replaced", ""),
            status              = row.get("status", "IN_PROGRESS"),
            cost                = float(row.get("cost", 0.0)),
            notes               = row.get("notes", ""),
        )

    @property
    def is_ongoing(self) -> bool:
        return self.status == "IN_PROGRESS"
