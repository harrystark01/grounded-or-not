from grounded.split import split


def test_offsets():
    text = "Sure! Happy to help. Ready?\n- Item is free but it must be unused; delivery takes 2.5 days."
    parts = split(text)
    assert [x.resolved for x in parts] == ["Item is free", "Item must be unused", "delivery takes 2.5 days"]
    assert all(text[slice(*x.span)] == x.text for x in parts)


def test_list():
    assert len(split("Tea and coffee are free. • Must be hot.")) == 2
    assert split("Tea is free. Must be hot.")[-1].resolved == "Tea Must be hot"
