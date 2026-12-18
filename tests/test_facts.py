from grounded.facts import extract


def test_units():
    assert extract("Trials last two weeks") == extract("Trials last 14 days")
    assert extract("within 5-7 business days").quantities == (("", "within", "5-7", "business day"),)
    assert [q[-1] for q in extract("$10 and 15%").quantities] == ["dollar", "%"]


def test_scope():
    assert extract("not refundable").negative == ("refundable",)
    assert extract("refundable, not instantly").negative == ("instantly",)
    assert extract("may return unless damaged").condition == "unless damaged"
    assert extract("must register").modes == ("must",)
