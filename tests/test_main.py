"""Tests for main.py and report.py (no network needed)."""
import os
import tempfile
from contextlib import redirect_stdout
from datetime import date, time
from io import StringIO
from unittest.mock import patch

from main import (ask_until_valid, check_settings, parse_core, parse_date,
                  parse_duration, parse_name, parse_weekday)
from report import format_report, save_report

# --- parse functions (US1, US2) ---
assert parse_date("2026-11-02")[0] == date(2026, 11, 2)
assert parse_date("2026-02-30")[1] is not None        # day does not exist
assert parse_date("02.11.2026")[1] is not None        # wrong format
assert parse_weekday(" Thursday ")[0] == 3
assert parse_weekday("Donnerstag")[1] is not None
assert parse_duration("90")[0] == 90
assert parse_duration("15")[1] is None and parse_duration("240")[1] is None
assert parse_duration("14")[1] is not None            # too short
assert parse_duration("241")[1] is not None           # too long
assert parse_duration("1.5")[1] is not None           # not whole minutes
assert parse_core("")[0] == (time(9, 0), time(17, 0))  # Enter keeps the default
assert parse_core("08:30-16:30")[0] == (time(8, 30), time(16, 30))
assert parse_core("25:00-17:00")[1] is not None       # impossible time
assert parse_core("17:00-09:00")[1] is not None       # start not before end

# --- parse_name ---
assert parse_name("")[0] == "Team meeting"             # Enter keeps the default
assert parse_name("  Weekly sync ")[0] == "Weekly sync"
assert parse_name("x" * 41)[1] is not None             # too long
assert parse_name("x" * 40)[1] is None                 # just long enough

# --- check_settings ---
core = {"DE": (time(9, 0), time(17, 0)), "US": (time(9, 0), time(17, 0))}
ok = {"name": "Weekly sync", "start": date(2026, 11, 2), "end": date(2026, 11, 30),
      "weekday": 3, "duration": 90, "core": core}
assert check_settings(ok) is None
assert check_settings({**ok, "end": date(2026, 11, 1)}) is not None    # end before start
assert check_settings({**ok, "end": date(2027, 12, 1)}) is not None    # over 366 days
short = {"DE": (time(9, 0), time(10, 0)), "US": core["US"]}
assert check_settings({**ok, "core": short}) is not None              # core < meeting

# --- ask_until_valid asks again after a wrong answer ---
output = StringIO()
with patch("builtins.input", side_effect=["abc", "500", "60"]) as asked:
    with redirect_stdout(output):
        value = ask_until_valid("Length: ", parse_duration)
assert value == 60 and asked.call_count == 3
assert "between 15 and 240" in output.getvalue()

# --- format_report (US3, US4, US7) ---
text = format_report([], {"DE": 0, "US": 0},
                     [(date(2026, 11, 26), "Thanksgiving Day (US)")],
                     "cache, saved on 2026-11-16", "DE", ok)
assert text.startswith("Holiday data from cache, saved on 2026-11-16")
assert "Fair Meeting Plan: Weekly sync" in text
assert "Period:      2026-11-02 to 2026-11-30, every Thursday" in text
assert "Core hours:  DE 09:00-17:00 (Berlin), US 09:00-17:00 (Chicago)" in text
assert "2026-11-26  Thanksgiving Day (US)" in text
assert "drawn at random: DE" in text
assert "Holiday data from" not in format_report([], {"DE": 0, "US": 0}, [], "api", "US", ok)

# --- save_report asks before overwriting (US7) ---
with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "output", "plan.txt")
    assert save_report("first", path) is True
    with patch("builtins.input", return_value="n"), redirect_stdout(StringIO()):
        assert save_report("second", path) is False
    with open(path, encoding="utf-8") as file:
        assert file.read() == "first"                  # not overwritten
    with patch("builtins.input", return_value="y"):
        assert save_report("second", path) is True

print("All tests passed.")
