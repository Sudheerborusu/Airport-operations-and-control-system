# =============================================================================
# models/staff.py — Ground Staff Data Model
# =============================================================================

from dataclasses import dataclass


@dataclass
class Staff:
    """Represents a ground staff member."""

    staff_id:           str
    name:               str
    role:               str          # MARSHAL, REFUELER, CLEANER, SECURITY, etc.
    shift_start:        str          # HH:MM
    shift_end:          str          # HH:MM
    assigned_flight_id: str = ""
    status:             str = "AVAILABLE"   # AVAILABLE / ASSIGNED / OFF_DUTY / ON_LEAVE
    phone:              str = ""
    employee_id:        str = ""
    notes:              str = ""

    def to_csv_row(self) -> dict:
        return {
            "staff_id":             self.staff_id,
            "name":                 self.name,
            "role":                 self.role,
            "shift_start":          self.shift_start,
            "shift_end":            self.shift_end,
            "assigned_flight_id":   self.assigned_flight_id,
            "status":               self.status,
            "phone":                self.phone,
            "employee_id":          self.employee_id,
            "notes":                self.notes,
        }

    @classmethod
    def from_csv_row(cls, row: dict) -> "Staff":
        return cls(
            staff_id            = row["staff_id"],
            name                = row["name"],
            role                = row["role"],
            shift_start         = row.get("shift_start", "00:00"),
            shift_end           = row.get("shift_end", "08:00"),
            assigned_flight_id  = row.get("assigned_flight_id", ""),
            status              = row.get("status", "AVAILABLE"),
            phone               = row.get("phone", ""),
            employee_id         = row.get("employee_id", ""),
            notes               = row.get("notes", ""),
        )

    @property
    def is_available(self) -> bool:
        return self.status == "AVAILABLE"
