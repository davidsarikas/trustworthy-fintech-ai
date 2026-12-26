"""R2 tests: each tool, input validation, no ground-truth leak, and the real MCP protocol.

Expected values are the seed-42 figures in datasets/quillfinch/DATA_CARD.md, measured
independently of this server, so they also check the server's metric definitions.
"""

import json
import subprocess
import sys
from pathlib import Path

import anyio
import pytest
import server
from mcp import Client, StdioServerParameters
from mcp.server.mcpserver.exceptions import ToolError

ROOT = Path(__file__).resolve().parents[2]
SERVER = Path(__file__).with_name("server.py")


@pytest.fixture(scope="module", autouse=True)
def data(tmp_path_factory):
    out = tmp_path_factory.mktemp("quillfinch")
    gen = ROOT / "datasets" / "quillfinch" / "generate.py"
    subprocess.run(
        [sys.executable, gen, "--seed", "42", "--out", out], check=True, capture_output=True
    )
    server.DATA_DIR, server._con = out, None
    yield out
    server._con = None


def rows(metric, **kw):
    return server.query_metric(metric, **kw)["rows"]


# --- describe_dataset ------------------------------------------------------------------------


def test_describe_lists_metrics_dimensions_and_period():
    d = server.describe_dataset()
    assert set(d["metrics"]) == set(server.METRICS)
    assert "P07" in d["dimensions"]["partner_id"]["values"]
    assert d["dimensions"]["corridor"]["for"] == "transaction metrics only"
    assert d["period"]["last_day"] == "2026-01-04"


def test_no_ground_truth_leaks_through_any_tool():
    text = json.dumps(
        [
            server.describe_dataset(),
            server.funnel(),
            server.query_metric("signups"),
            server.unit_economics("partner_id"),
        ]
    ).lower()
    for leak in ("ground_truth", "pattern", "inject", "misconfig", "fraud", "srm", "trap"):
        assert leak not in text


# --- query_metric: values match the data card ------------------------------------------------


def test_p1_kyc_approval_de_small_business():
    f = {"segment": ["small_business"], "country": ["DE"]}
    assert rows("kyc_approval_rate", filters=f, weeks=[0, 29]) == [{"value": 0.8209, "n": 681}]
    assert rows("kyc_approval_rate", filters=f, weeks=[30, 48]) == [{"value": 0.3744, "n": 617}]


def test_baseline_comparison_does_the_arithmetic():
    (r,) = rows("activation_rate", weeks=[40, 48], baseline_weeks=[30, 39])
    assert (r["value"], r["n"], r["baseline_value"], r["baseline_n"]) == (
        0.3526,
        8502,
        0.4151,
        5613,
    )
    assert r["change"] == round(r["value"] - r["baseline_value"], 4)
    assert r["relative_change"] == round(r["change"] / r["baseline_value"], 4)


def test_group_by_dimension_and_week():
    by_partner = {r["partner_id"]: r for r in rows("dispute_rate", group_by=["partner_id"])}
    assert by_partner["P04"]["value"] == 0.026 and by_partner["P04"]["n"] == 3620
    weekly = rows("signups", group_by=["week"], filters={"channel": "paid_social"})
    assert [r["week"] for r in weekly] == list(range(52))


def test_money_and_ratio_metrics_are_rounded():
    (r,) = rows("contribution_gbp", filters={"corridor": ["GBP-PLN", "EUR-PLN"]}, weeks=[20, 51])
    assert isinstance(r["value"], float) and r["value"] == round(r["value"], 2)
    p07 = rows("contribution_to_acquisition_cost", filters={"partner_id": ["P07"]})[0]["value"]
    assert 0 <= p07 < 0.2


# --- decompose_change ------------------------------------------------------------------------


def test_decompose_finds_p2_mix_shift_and_p1_rate_change():
    p2 = server.decompose_change("activation_rate", "channel", [40, 48], [30, 39])
    assert p2["change"] < 0 and p2["mix_effect"] / p2["change"] > 0.9  # a mix shift
    p1 = server.decompose_change(
        "kyc_approval_rate", "segment", [30, 48], [0, 29], filters={"country": ["DE"]}
    )
    by_seg = {r["segment"]: r for r in p1["segments"]}
    assert by_seg["small_business"]["rate_effect"] < -0.1 < by_seg["consumer"]["rate_effect"]
    for d in (p1, p2):
        parts = d["mix_effect"] + d["rate_effect"] + d["interaction_effect"]
        assert abs(parts - d["change"]) <= 0.0002  # equal up to 4-dp rounding


@pytest.mark.parametrize(
    "args",
    [("signups", "channel"), ("activation_rate", "week"), ("activation_rate", "corridor")],
)
def test_decompose_rejects_non_rates_and_bad_dimensions(args):
    with pytest.raises(ToolError):
        server.decompose_change(*args, [40, 48], [30, 39])


# --- unit_economics --------------------------------------------------------------------------


def test_unit_economics_finds_p3_and_p5():
    r = server.unit_economics("partner_id", filters={"channel": ["partner"]})
    worst, p04 = r["groups"][0], next(g for g in r["groups"] if g["partner_id"] == "P04")
    assert (worst["partner_id"], worst["earned_per_1_spent"]) == ("P07", 0.05)
    assert worst["left_total_gbp"] == -58818.31  # same as the R4 script on its CSV example
    assert p04["left_each_gbp"] > 0 and len(r["stands_out"]) == 1
    assert "dispute_losses" in r["stands_out"][0] and "P04" in r["stands_out"][0]
    assert p04["share_of_revenue"]["dispute_losses"] == 0.149
    assert r["everyone"]["customers"] == sum(g["customers"] for g in r["groups"])


def test_unit_economics_before_disputes_matches_query_metric():
    # earned + dispute losses = the transaction contribution query_metric reports
    groups = server.unit_economics("channel")["groups"]
    contribution = {
        r["channel"]: r["value"] for r in rows("contribution_per_signup_gbp", group_by=["channel"])
    }
    for g in groups:
        before = g["earned_each_gbp"] + g["dispute_losses_gbp"] / g["customers"]
        assert before == pytest.approx(contribution[g["channel"]], abs=0.011)


def test_unit_economics_flags_new_customers_and_compares_fairly():
    r = server.unit_economics("channel")
    assert r["too_new"] == ["paid_social"] and r["suggested_week"] == 25
    fair = server.unit_economics("channel", signed_up_before_week=r["suggested_week"])
    social = next(g for g in fair["groups"] if g["channel"] == "paid_social")
    assert social["earned_per_1_spent"] > 1 and fair["too_new"] == []


@pytest.mark.parametrize(
    "args",
    [
        {"group_by": "corridor"},
        {"group_by": "week"},
        {"group_by": "channel", "signed_up_before_week": 0},
        {"group_by": "channel", "signed_up_before_week": 52},
        {"group_by": "channel", "filters": {"partner_id": ["P99"]}},
        {"group_by": "channel", "filters": {"nope": ["x"]}},
    ],
)
def test_unit_economics_rejects_bad_input(args):
    with pytest.raises(ToolError):
        server.unit_economics(**args)


# --- funnel ----------------------------------------------------------------------------------


def test_funnel_counts_decrease_and_match_query_metric():
    steps = server.funnel(weeks=[0, 29])["steps"]
    counts = [s["customers"] for s in steps]
    assert counts == sorted(counts, reverse=True)
    assert counts[0] == rows("signups", weeks=[0, 29])[0]["value"]
    assert steps[2]["conversion_from_previous"] == 0.8825


# --- validation (trust boundary) -------------------------------------------------------------


@pytest.mark.parametrize(
    "kwargs",
    [
        {"metric": "drop_table"},
        {"metric": "signups", "group_by": ["corridor"]},  # transaction-only dimension
        {"metric": "signups", "group_by": ["segment; DROP TABLE cust"]},
        {"metric": "signups", "filters": {"country": ["GB' OR '1'='1"]}},
        {"metric": "signups", "filters": {"week": ["3"]}},
        {"metric": "signups", "filters": {"country": []}},
        {"metric": "signups", "weeks": [10, 5]},
        {"metric": "signups", "weeks": [0, 60]},
        {"metric": "signups", "group_by": ["week"], "baseline_weeks": [0, 5]},
        {"metric": "signups", "group_by": ["segment", "country", "channel"]},
        {"metric": "transactions", "group_by": ["week", "corridor"]},  # 52 x 9 > row cap
    ],
)
def test_bad_input_is_rejected(kwargs):
    with pytest.raises(ToolError):
        server.query_metric(**kwargs)


def test_filtered_query_works_as_the_first_call():
    server._con = None  # fresh server: nothing loaded yet
    assert rows("signups", filters={"channel": ["paid_social"]}, weeks=[0, 0])[0]["value"] > 0


def test_funnel_validates_filters():
    with pytest.raises(ToolError):
        server.funnel(filters={"channel": ["tv"]})


# --- MCP protocol ----------------------------------------------------------------------------


def test_in_memory_client_lists_read_only_tools_and_calls_one():
    async def main():
        async with Client(server.mcp) as c:
            tools = (await c.list_tools()).tools
            assert {t.name for t in tools} == {
                "describe_dataset",
                "query_metric",
                "funnel",
                "decompose_change",
                "unit_economics",
            }
            assert all(t.annotations.read_only_hint for t in tools)
            ok = await c.call_tool("query_metric", {"metric": "signups", "weeks": [0, 0]})
            assert not ok.is_error and ok.structured_content["rows"][0]["value"] > 0
            bad = await c.call_tool("query_metric", {"metric": "nope"})
            assert bad.is_error and "Allowed" in bad.content[0].text

    anyio.run(main)


def test_stdio_launch_from_repo_root(data):
    # How Claude Code and Codex start it. Also proves the repo's mcp/ folder doesn't shadow
    # the installed mcp package.
    params = StdioServerParameters(
        command=sys.executable, args=[str(SERVER)], cwd=ROOT, env={"QUILLFINCH_DATA": str(data)}
    )

    async def main():
        async with Client(params) as c:
            res = await c.call_tool("funnel", {"weeks": [0, 29]})
            assert not res.is_error and res.structured_content["steps"][2]["customers"] > 0

    anyio.run(main)
