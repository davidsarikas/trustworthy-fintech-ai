"""Every checkpoint's expected output, checked in CI so the masterclass can't drift."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    out = tmp_path_factory.mktemp("quillfinch")
    gen = ROOT / "datasets" / "quillfinch" / "generate.py"
    subprocess.run(
        [sys.executable, gen, "--seed", "42", "--out", out], check=True, capture_output=True
    )
    return out


def run(script: str, data_dir=None) -> str:
    env = {**os.environ, **({"QUILLFINCH_DATA": str(data_dir)} if data_dir else {})}
    out = subprocess.run(
        [sys.executable, str(HERE / script)], capture_output=True, text=True, env=env
    )
    assert out.returncode == 0, out.stderr
    return out.stdout


def test_checkpoint_3_server_output(data_dir):
    out = run("ask_server.py", data_dir)
    assert "activation: 0.4151 -> 0.3526 change -0.0625" in out
    assert "decomposed: change -0.0624 mix -0.0611 rate -0.004" in out
    assert "bad input rejected: True" in out


def test_checkpoint_4_grounding_output():
    out = run("catch_a_fabrication.py")
    assert out == "passed: False\nungrounded: ['9,000']\n"
