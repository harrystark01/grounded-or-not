from grounded.aggregate import check


def test_risk():
    report = check("Delivery takes 2 days. Returns are free if unused. Shipping costs $7.",
                   "Delivery takes 3 days. Returns are free.")
    assert report["unsafe"] and report["score"] == .25
    assert report["omissions"][0]["text"] == "Shipping costs $7"
    assert check("", "")["score"] is None
