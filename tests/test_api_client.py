from api_client import parse_holidays

data = [
    {"date": "2026-11-26", "name": "Thanksgiving Day", "global": True},
    {"date": "2026-06-04", "name": "Corpus Christi", "global": False},
    {"name": "no date", "global": True},
]
assert parse_holidays(data) == {"2026-11-26": "Thanksgiving Day"}
assert parse_holidays([]) == {}
assert parse_holidays(None) == {}
assert parse_holidays(["no dict", 5]) == {}
print("All tests passed.")