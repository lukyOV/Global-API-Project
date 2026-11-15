from main import validate_input

ok = {"start": "2026-11-02", "end": "2026-11-30", "weekday": "Thursday",
      "time": "15:00", "team": "A:DE, B:US"}
clean, error = validate_input(ok)
assert error is None and clean["weekday"] == 3 and len(clean["team"]) == 2
assert validate_input({**ok, "start": "02.11.2026"})[1] is not None   # wrong format
assert validate_input({**ok, "start": "2026-12-01"})[1] is not None   # start after end
assert validate_input({**ok, "time": "25:00"})[1] is not None         # impossible time
assert validate_input({**ok, "team": "A:FR"})[1] is not None          # country code
assert validate_input({**ok, "weekday": "Donnerstag"})[1] is not None
assert validate_input({**ok, "team": ""})[1] is not None              # no members
print("All tests passed.")