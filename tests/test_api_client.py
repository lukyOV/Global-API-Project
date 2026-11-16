"""Tests for api_client.py (no network needed)."""
from api_client import parse_holidays

data = [
    {"date": "2026-11-26", "name": "Thanksgiving Day", "global": True},
    {"date": "2026-06-04", "name": "Corpus Christi", "global": False},  # regional
    {"name": "no date", "global": True},                                # field missing
    {"date": "2026-12-25", "name": "Christmas Day"},                    # no "global"
]
# Only the national holiday with all fields is kept (US3).
assert parse_holidays(data) == {"2026-11-26": "Thanksgiving Day"}

# Empty or broken answers give an empty dictionary and do not crash.
assert parse_holidays([]) == {}
assert parse_holidays(None) == {}
assert parse_holidays(["no dict", 5]) == {}
assert parse_holidays({"date": "2026-11-26"}) == {}  # a dict instead of a list

print("All tests passed.")
