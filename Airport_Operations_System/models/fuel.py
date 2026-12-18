# =============================================================================
# models/fuel.py — Fuel Transaction Record Model
# =============================================================================

from dataclasses import dataclass


@dataclass
class FuelRecord:
    """Represents a single fuel transaction."""

    fuel_id:            str
    aircraft_id:        str
    timestamp:          str          # YYYY-MM-DD HH:MM
    liters_added:       float
    fuel_type:          str          # Jet-A / Avgas / SAF
    technician_id:      str
    cost_per_liter:     float
    total_cost:         float = 0.0
    notes:              str = ""

    def __post_init__(self):
        if self.total_cost == 0.0:
            self.total_cost = round(self.liters_added * self.cost_per_liter, 2)

    def to_csv_row(self) -> dict:
        return {
            "fuel_id":          self.fuel_id,
            "aircraft_id":      self.aircraft_id,
            "timestamp":        self.timestamp,
            "liters_added":     self.liters_added,
            "fuel_type":        self.fuel_type,
            "technician_id":    self.technician_id,
            "cost_per_liter":   self.cost_per_liter,
            "total_cost":       self.total_cost,
            "notes":            self.notes,
        }

    @classmethod
    def from_csv_row(cls, row: dict) -> "FuelRecord":
        return cls(
            fuel_id         = row["fuel_id"],
            aircraft_id     = row["aircraft_id"],
            timestamp       = row["timestamp"],
            liters_added    = float(row.get("liters_added", 0)),
            fuel_type       = row.get("fuel_type", "Jet-A"),
            technician_id   = row.get("technician_id", ""),
            cost_per_liter  = float(row.get("cost_per_liter", 85.50)),
            total_cost      = float(row.get("total_cost", 0)),
            notes           = row.get("notes", ""),
        )
