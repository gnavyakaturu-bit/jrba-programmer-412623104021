# Vaigai Parcel Service (VPS) Tool

Python tool that checks daily courier bookings, finds the shortest van route and
calculates parcel charges. Only the Python standard library and pytest are used.

## How to run
```
python -m venv .venv
.venv\Scripts\activate        (Windows)   or   source .venv/bin/activate
pip install -r requirements.txt
python vps.py summary data/bookings.csv
python -m pytest
```

## Commands of vps.py
| Command | What it does | Exit codes |
|---|---|---|
| `python vps.py summary <bookings.csv>` | Prints valid bookings, rejected rows, total charge and count by service | 0 = ok, 1 = file not found |
| `python vps.py export <bookings.csv> <output.json>` | Writes valid_count, rejected, total_charge and parcels to a JSON file (creates the folder) | 0 = ok, 1 = file not found |
| `python vps.py route <from> <to> [--roads <file>]` | Prints shortest route and km, or "No route from ... to ..." | 0 = ok (also when no route), 1 = unknown town / file not found |
