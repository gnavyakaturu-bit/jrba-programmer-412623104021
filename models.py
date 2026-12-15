"""Parcel classes and Hub for Vaigai Parcel Service (Task 2)."""
import math
import re


class InvalidStatusError(Exception):
    """Raised when a parcel status change is not allowed."""


# AI-assisted (Claude), checked by me
class Parcel:
    """Base parcel: validates input, tracks status and history."""

    service = "base"
    _NEXT = {"BOOKED": "IN_TRANSIT", "IN_TRANSIT": "OUT_FOR_DELIVERY",
             "OUT_FOR_DELIVERY": "DELIVERED"}

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not re.fullmatch(r"VPS[0-9]{4}", parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id!r} (must be VPS + 4 digits)")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender must not be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination must not be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Weight must be a number, got {weight_kg!r}")
        if not (0 < weight_kg <= 30):
            raise ValueError(f"Weight must be more than 0 and at most 30 kg, got {weight_kg}")
        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Weight rounded UP to whole kg, minimum 1."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Charge in rupees; each subclass overrides this."""
        raise NotImplementedError

    def _set_status(self, new_status):
        self.status = new_status
        self.history.append(new_status)

    def advance(self):
        """Move to the next status in the delivery flow."""
        if self.status not in self._NEXT:
            raise InvalidStatusError(f"Cannot advance a parcel that is {self.status}")
        self._set_status(self._NEXT[self.status])

    def mark_returned(self):
        """Mark as RETURNED (only from IN_TRANSIT or OUT_FOR_DELIVERY)."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return a parcel that is {self.status}")
        self._set_status("RETURNED")

    def to_dict(self):
        """Parcel details as a dict."""
        return {"parcel_id": self.parcel_id, "sender": self.sender,
                "destination": self.destination, "service": self.service,
                "weight_kg": self.weight_kg, "charge": self.charge()}

    def __repr__(self):
        return (f"{type(self).__name__}('{self.parcel_id}', '{self.destination}', "
                f"{self.weight_kg} kg, {self.status})")


class StandardParcel(Parcel):
    service = "standard"

    def charge(self):
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    service = "express"

    def charge(self):
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    service = "fragile"

    def charge(self):
        return super().charge() + 25


SERVICE_CLASSES = {"standard": StandardParcel, "express": ExpressParcel,
                   "fragile": FragileParcel}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Return the right Parcel subclass for the service name."""
    name = str(service).strip()
    cls = SERVICE_CLASSES.get(name.lower())
    if cls is None:
        raise ValueError(f"Unknown service: {name}")
    return cls(parcel_id, sender, destination, weight_kg)


class Hub:
    """A hub storing parcels by parcel_id."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        counts = {}
        for p in self._parcels.values():
            counts[p.status] = counts.get(p.status, 0) + 1
        return counts

    def total_revenue(self):
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
