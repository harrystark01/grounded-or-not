import json
import subprocess
import sys
from grounded.render import render
from grounded.aggregate import check


def run(*args):
    return subprocess.run([sys.executable, "-m", "grounded", "check", *args],
                          input=b"Processing costs $11.", capture_output=True)


def test_bytes():
    a, b = (run("policy.txt", "-", "--json") for _ in range(2))
    assert a.stdout == b.stdout and a.returncode == 1 and json.loads(a.stdout)["unsafe"]


def test_examples():
    for name, code in [("supported",0), ("mixed",0), ("unsupported",1)]:
        assert run("policy.txt", "examples/"+name+".txt").returncode == code
    err = run("-", "-")
    assert err.returncode == 2 and b"Traceback" not in err.stderr


def test_render():
    assert "SUPPORTED" in render(check("Cats sleep", "Cats sleep"), color=True)
