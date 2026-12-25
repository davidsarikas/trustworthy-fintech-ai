import subprocess
import sys
from pathlib import Path

import pytest
from stop_number import people_needed, stop_number


def test_break_even_matches_the_hand_calculation():
    # 60,000 / (6 x 12) = 833.3, so 834 users; 834 / 4,000 = 20.85%, shown as 20.8%
    text = stop_number(60_000, 4_000, 6, 12)
    assert "834 active users, 20.8%" in text and "STOP BELOW: 20.8%" in text
    assert "worth half as much: 41.7%" in text  # 1,667 / 4,000


def test_exact_break_even_is_not_rounded_up():
    assert "100 active users, 10.0%" in stop_number(1_200, 1_000, 1, 12)


def test_interest_needs_a_higher_bar_than_use():
    text = stop_number(12_000, 10_000, 10, 12, follow=0.25, per_week=50)
    assert "100 active users, 1.0%" in text and "STOP BELOW: 4.0% saying yes" in text
    assert f"{people_needed(0.04):,}, or 8 weeks" in text  # 369 people


def test_running_cost_counts():
    assert "Has to earn back: 24,000" in stop_number(12_000, 10_000, 10, 12, running=1_000)


def test_says_when_it_cannot_work():
    assert "CAN'T PAY BACK on these inputs" in stop_number(1_000_000, 100, 1, 12)
    assert "more than everyone" in stop_number(60_000, 4_000, 6, 12, follow=0.1)
    assert "more people than you can reach" in stop_number(100, 1_000, 10, 12)


@pytest.mark.parametrize("kw", [{"reach": 0}, {"value": -1}, {"follow": 30}, {"per_week": 0}])
def test_bad_input_rejected(kw):
    with pytest.raises(ValueError):
        stop_number(**{"cost": 1, "reach": 10, "value": 1, "months": 1, **kw})


def test_missing_inputs_are_named_not_guessed():
    script = Path(__file__).with_name("stop_number.py")
    out = subprocess.run(
        [sys.executable, str(script), "--cost", "5000"], capture_output=True, text=True, check=True
    ).stdout
    assert "NO STOP NUMBER YET" in out and "- reach:" in out and "- cost:" not in out
