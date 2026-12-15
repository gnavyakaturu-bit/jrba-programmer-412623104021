"""Command-line tool for Vaigai Parcel Service (Task 3)."""
import argparse
import csv
import json
import os
import sys

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Claude), checked by me
def load_bookings(path):
    """Return (hub, rejected). Bad rows are rejected with line number and reason."""
    hub = Hub("Tiruchirappalli")
    rejected = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            line = reader.line_num
            if line == 1 or not row:      # header or empty line
                continue
            row = [v.strip() for v in row]
            if len(row) != 5:
                rejected.append({"line": line, "reason": f"Expected 5 values, got {len(row)}"})
                continue
            parcel_id, sender, destination, weight_text, service = row
            try:
                weight = float(weight_text)
            except ValueError:
                rejected.append({"line": line, "reason": f"Weight is not a number: {weight_text!r}"})
                continue
            if weight.is_integer():
                weight = int(weight)
            try:
                hub.add(make_parcel(parcel_id, sender, destination, weight, service))
            except ValueError as err:
                rejected.append({"line": line, "reason": str(err)})
    return hub, rejected


def load_roads(path):
    """Read roads.csv and return graph."""
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            row = [v.strip() for v in row]
            if len(row) == 3:
                try:
                    rows.append((row[0], row[1], int(row[2])))
                except ValueError:
                    pass
    return build_graph(rows)


def cmd_summary(args):
    hub, rejected = load_bookings(args.bookings)
    counts = {}
    for p in hub:
        counts[p.service] = counts.get(p.service, 0) + 1
    by_service = ", ".join(f"{s}={counts[s]}" for s in sorted(counts))
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {sum(p.charge() for p in hub)}")
    print(f"By service: {by_service}")
    return 0


def cmd_export(args):
    hub, rejected = load_bookings(args.bookings)
    parcels = [p.to_dict() for p in hub]
    data = {"valid_count": len(hub), "rejected": rejected,
            "total_charge": sum(p["charge"] for p in parcels), "parcels": parcels}
    folder = os.path.dirname(args.output)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Wrote {args.output} ({len(parcels)} parcels)")
    return 0


def cmd_route(args):
    graph = load_roads(args.roads)
    km, path = shortest_route(graph, args.origin, args.destination)
    if km is None:
        print(f"No route from {args.origin} to {args.destination}")
    else:
        print(f"{' -> '.join(path)} ({km} km)")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="vps.py", description="Vaigai Parcel Service tool")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("summary", help="Print booking summary")
    p.add_argument("bookings")
    p.set_defaults(func=cmd_summary)
    p = sub.add_parser("export", help="Write bookings report as JSON")
    p.add_argument("bookings")
    p.add_argument("output")
    p.set_defaults(func=cmd_export)
    p = sub.add_parser("route", help="Shortest van route between two towns")
    p.add_argument("origin")
    p.add_argument("destination")
    p.add_argument("--roads", default="data/roads.csv")
    p.set_defaults(func=cmd_route)
    return parser


def main(argv=None):
    """Run the CLI and return the exit code."""
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as err:
        print(f"Error: file not found: {err.filename}", file=sys.stderr)
        return 1
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
