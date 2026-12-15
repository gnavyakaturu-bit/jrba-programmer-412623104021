import json

import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----

# ---------- algorithms ----------
def test_binary_search_missing_and_empty():
    data = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(data, 21) == 3
    assert algorithms.binary_search(data, 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_merge_sort_stable_and_input_unchanged():
    original = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1002", "Thanjavur"),
                ("VPS1011", "Madurai"), ("VPS1005", "Kumbakonam")]
    copy = list(original)
    result = algorithms.merge_sort(original, key=lambda r: r[1])
    assert [r[0] for r in result] == ["VPS1003", "VPS1005", "VPS1001", "VPS1011", "VPS1002"]
    assert original == copy
    assert algorithms.merge_sort([42, 7, 19, 7, 3, 25]) == [3, 7, 7, 19, 25, 42]


def test_find_duplicates():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]


def test_top_k_heaviest_ties_and_edges():
    p = [("VPS1001", 2.5), ("VPS1003", 12), ("VPS1012", 18.4), ("VPS1013", 12)]
    assert algorithms.top_k_heaviest(p, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(p, 0) == []
    assert len(algorithms.top_k_heaviest(p, 99)) == 4


def test_shortest_route_cases():
    g = vps.load_roads("data/roads.csv")
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Madurai") == (
        165, ["Tiruchirappalli", "Dindigul", "Madurai"])
    assert algorithms.shortest_route(g, "Madurai", "Ariyalur")[0] == 260
    assert algorithms.shortest_route(g, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(g, "Madurai", "Madurai") == (0, ["Madurai"])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(g, "Trichy", "Madurai")


# ---------- models ----------
def test_all_service_charges():
    assert models.make_parcel("VPS1002", "K", "T", 0.8, " EXPRESS ").charge() == 90
    f = models.make_parcel("VPS1003", "A", "K", 12, "fragile")
    assert f.charge() == 305
    assert isinstance(f, models.StandardParcel)


@pytest.mark.parametrize("pid,w", [("VPS12", 5), ("VPS1001", 0), ("VPS1001", 30.5),
                                   ("VPS1001", -2), ("VPS1001", True), ("VPS1001", "5")])
def test_parcel_rejects_bad_input(pid, w):
    with pytest.raises(ValueError):
        models.StandardParcel(pid, "A", "B", w)


def test_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 1, "overnight")


def test_status_flow_and_errors():
    p = models.make_parcel("VPS1001", "A", "B", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()
    for _ in range(3):
        p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()


def test_hub_behaviour():
    hub = models.Hub("Trichy")
    hub.add(models.make_parcel("VPS1001", "A", "Madurai", 2.5, "standard"))
    hub.add(models.make_parcel("VPS1002", "B", "Thanjavur", 0.8, "express"))
    hub.add(models.make_parcel("VPS1003", "C", "Karur", 12, "fragile"))
    assert len(hub) == 3 and hub.total_revenue() == 495
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "B", "Thanjavur", 1, "express"))
    assert hub.find("VPS9999") is None
    p = hub.find("VPS1002")
    p.advance()
    p.mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}


# ---------- vps ----------
def test_load_bookings_official_file():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [r["line"] for r in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"


def test_export_creates_folder(tmp_path, capsys):
    out = tmp_path / "newfolder" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(out)]) == 0
    data = json.loads(out.read_text())
    assert data["valid_count"] == 11 and data["total_charge"] == 2085
    assert data["parcels"][0]["parcel_id"] == "VPS1001"
    assert "(11 parcels)" in capsys.readouterr().out


def test_route_command_and_errors(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert "Tiruchirappalli -> Dindigul -> Madurai (165 km)" in capsys.readouterr().out
    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err
    assert vps.main(["summary", "missing.csv"]) == 1
    assert "Error: file not found: missing.csv" in capsys.readouterr().err


# ---------- billing: one test per bug ----------
def test_bug2_chargeable_weight_takes_higher():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_bug3_parse_amount_with_comma():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_bug4_discount_slab_boundaries():
    assert [billing.discount_percent(x) for x in (4999, 5000, 19999, 20000)] == [0, 5, 5, 10]


def test_bug5_add_line_default_list_not_shared():
    billing.add_line("Parcel VPS1001", 100)
    assert billing.add_line("Parcel VPS1002", 90) == [{"description": "Parcel VPS1002", "amount": 90}]


def test_bug6_invoice_total_counts_first_line():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([{"amount": 4000}])["total"] == 4720
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}
