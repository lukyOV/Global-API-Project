from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from main import get_user_input, validate_input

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

answers = ["not a date", "2026-11-02", "2026-10-30", "2026-11-30",
           "Thursday", "15:00", "A:DE"]
output = StringIO()
with patch("builtins.input", side_effect=answers) as mocked_input:
    with redirect_stdout(output):
        collected = get_user_input()

prompts = [call.args[0] for call in mocked_input.call_args_list]
assert prompts[:4] == [
    "Start date (YYYY-MM-DD): ",
    "Start date (YYYY-MM-DD): ",
    "End date (YYYY-MM-DD): ",
    "End date (YYYY-MM-DD): ",
]
assert "The start date must look like 2026-11-02." in output.getvalue()
assert "The start date must be before or on the end date." in output.getvalue()
assert collected["start"] == "2026-11-02" and collected["end"] == "2026-11-30"
assert validate_input({**ok, "time": "09:00"})[1] is not None   # Chicago would be 02:00
assert validate_input({**ok, "time": "17:00"})[1] is None       # still allowed

print("All tests passed.")