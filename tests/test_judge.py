import pytest
from grounded.aggregate import check


@pytest.mark.parametrize("answer,label", [
    ("Delivery takes 2 days", "SUPPORTED"), ("Delivery takes 3 days", "CONTRADICTED"),
    ("Delivery takes 2 days worldwide", "PARTIAL"), ("Delivery requires ID", "UNSUPPORTED"),
    ("Orange juice", "OFF_TOPIC"), ("Delivery might take 2 days", "UNCERTAIN")])
def test_judge(answer, label):
    assert check("Delivery takes 2 days", answer)["counts"][label] == 1


def test_conflict():
    assert check("Pickup is free. Pickup is not free.", "Pickup is free")["counts"]["UNCERTAIN"] == 1
