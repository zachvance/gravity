"""Kept so `python main.py` still works. Same as `python -m gravity`."""

from gravity.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
