"""Run one command and keep a gzip receipt: python scripts/receipt.py <receipt.json.gz> -- <command ...>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit"))
from prt import integrity  # noqa: E402


def main(argv):
    if len(argv) < 3 or argv[1] != "--":
        raise SystemExit(__doc__)
    receipt = integrity.run_with_receipt(argv[2:], argv[0], timeout=3600)
    sys.stdout.write(receipt["stdout"][-4000:])
    sys.stderr.write(receipt["stderr"][-4000:])
    return receipt["returncode"] if receipt["returncode"] is not None else 124


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
