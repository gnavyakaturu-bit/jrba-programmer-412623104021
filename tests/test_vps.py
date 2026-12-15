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
