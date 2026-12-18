from grounded.retrieve import retrieve
from grounded.facts import extract


def test_rank():
    ref = "Delivery is free. Delivery takes 3 days."
    assert retrieve(ref, extract("Shipment takes 6 days"))[0][1].span == (18, 39)
    assert retrieve(ref, extract("Bananas")) == []


def test_window():
    assert retrieve("Cats sleep. Dogs bark.", extract("Cats and dogs"))[0][1].text == "Cats sleep. Dogs bark"
