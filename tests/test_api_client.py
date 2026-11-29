"""Tests for api_client.py (no network needed)."""
import socket
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from api_client import fetch_holidays, parse_holidays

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

# fetch_holidays without network: urlopen, the cache and print are replaced.
# A timeout (also socket.timeout from Python 3.9) and no cache: no crash, no data.
with patch("urllib.request.urlopen", side_effect=socket.timeout("timed out")), \
        patch("api_client._load_cache", return_value=None), \
        redirect_stdout(StringIO()) as output:
    assert fetch_holidays("DE", 2026) == (None, None)
assert "took too long" in output.getvalue()

# An answer without national holidays is never saved; the cache is used instead.
with patch("urllib.request.urlopen"), \
        patch("api_client.json.load", return_value=[]), \
        patch("api_client._save_cache") as save, \
        patch("api_client._load_cache", return_value=data), \
        patch("api_client.os.path.getmtime", return_value=0), \
        redirect_stdout(StringIO()):
    result, source = fetch_holidays("US", 2026)
assert save.call_count == 0
assert result == data and source.startswith("cache, saved on")

# A valid answer comes from the API and is saved to the cache.
with patch("urllib.request.urlopen"), \
        patch("api_client.json.load", return_value=data), \
        patch("api_client._save_cache") as save:
    assert fetch_holidays("US", 2026) == (data, "api")
assert save.call_count == 1

print("All tests passed.")
