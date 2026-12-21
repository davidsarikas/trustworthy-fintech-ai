import pytest
from mix_rate import decompose


def test_pure_mix_shift():
    # Rates unchanged; the low-rate segment doubles its share.
    r = decompose({"a": (50, 0.6), "b": (50, 0.2)}, {"a": (50, 0.6), "b": (150, 0.2)})
    assert r["rate_effect"] == pytest.approx(0) and r["interaction_effect"] == pytest.approx(0)
    assert r["mix_effect"] == pytest.approx(r["change"]) == pytest.approx(0.3 - 0.4)


def test_pure_rate_change():
    r = decompose({"a": (50, 0.6), "b": (50, 0.2)}, {"a": (50, 0.6), "b": (50, 0.1)})
    assert r["mix_effect"] == pytest.approx(0)
    assert r["rate_effect"] == pytest.approx(-0.05) == pytest.approx(r["change"])


def test_effects_always_sum_to_the_change():
    r = decompose({"a": (30, 0.5), "b": (70, 0.3)}, {"a": (80, 0.45), "c": (20, 0.9)})
    parts = r["mix_effect"] + r["rate_effect"] + r["interaction_effect"]
    assert parts == pytest.approx(r["change"])


def test_empty_period_rejected():
    with pytest.raises(ValueError):
        decompose({}, {"a": (1, 0.5)})
