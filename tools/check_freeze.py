"""Verify the original held-out data, engine and evaluation transcript."""
import difflib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FREEZE = "dcff9ad6767f36547a9dcd726306bc9936e4e90d"
HELDOUT = "10938ec737bfa04656ba1a3839c42e6c51c8bfe6"


def output(*args):
    return subprocess.check_output(args, cwd=ROOT, encoding="utf8")


def main():
    path = "cases/heldout.json"
    for rev, blob in (("HEAD", output("git", "rev-parse", "HEAD:" + path)),
                      ("worktree", output("git", "hash-object", path))):
        if blob.strip() != HELDOUT:
            sys.exit(f"{rev}: expected held-out blob {HELDOUT}, found {blob.strip()}")
    print(f"PASS held-out blob {HELDOUT}")

    paths = ["--", "grounded", ":!grounded/server.py"]
    subprocess.run(["git", "diff", "--exit-code", FREEZE, "HEAD", *paths],
                   cwd=ROOT, check=True)
    if output("git", "status", "--porcelain", *paths):
        sys.exit("Uncommitted engine changes")
    print(f"PASS frozen engine {FREEZE} (server excluded)")

    # Universal newline handling allows Windows CRLF and Linux LF.
    expected = (ROOT / "docs/first.txt").read_text(encoding="utf8")
    actual = output(sys.executable, "-m", "grounded", "eval")
    if actual != expected:
        diff = difflib.unified_diff(expected.splitlines(True), actual.splitlines(True),
                                    fromfile="docs/first.txt", tofile="current eval")
        sys.exit("".join(diff))
    print("PASS eval matches docs/first.txt")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
