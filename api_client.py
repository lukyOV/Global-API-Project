"""api_client.py: get public holidays from the Nager.Date API (with cache)."""
import json
import os
import socket
import urllib.error
import urllib.request
from datetime import datetime

CACHE_FOLDER = "cache"


def _cache_file(country: str, year: int) -> str:
    """Return the path of the cache file, for example cache/holidays_DE_2026.json."""
    return f"{CACHE_FOLDER}/holidays_{country}_{year}.json"


def _save_cache(data: list, country: str, year: int) -> None:
    """Save the answer of the API in the cache folder."""
    os.makedirs(CACHE_FOLDER, exist_ok=True)  # create the folder if needed
    with open(_cache_file(country, year), "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def _load_cache(country: str, year: int):
    """Return the saved answer from the cache folder, or None."""
    try:
        with open(_cache_file(country, year), encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return None  # no file, or the file is broken


def parse_holidays(data) -> dict:
    """Return a dictionary date -> name with only the national holidays.

    Regional holidays (for example Corpus Christi in some German states)
    have "global": false and are left out. Broken entries are skipped.
    """
    holidays = {}
    # The answer must be a list. Anything else gives {}.
    if not isinstance(data, list):
        return holidays
    for entry in data:
        if not isinstance(entry, dict):
            continue  # not a dictionary, skip it
        # .get() returns None if a field is missing, so nothing crashes.
        day = entry.get("date")
        name = entry.get("name")
        if entry.get("global") is True and day and name:
            holidays[day] = name
    return holidays


# fetch_holidays
# description, changed to request holidays from Nager.Date.
def fetch_holidays(country: str, year: int):
    """Return (data, source) for one country and year, or (None, None).

    source is "api" or a text like "cache, saved on 2026-11-16".
    """
    # Step 1: ask the API (HTTPS, wait at most 10 seconds)
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"
    data = None
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        print(f"The holiday service answered with an error: {error.code}")
    except urllib.error.URLError:
        print("No connection to the holiday service. Check your internet access.")
    except (TimeoutError, socket.timeout):
        # Before Python 3.10, a read timeout raises socket.timeout, which is
        # not a TimeoutError. From 3.10 on, both names mean the same error.
        print("The holiday service took too long to answer.")
    except json.JSONDecodeError:
        print("The holiday service sent data that is not valid JSON.")

    # Step 2: only an answer with at least one national holiday counts.
    # An empty answer is treated as an error, not as "no holidays".
    if len(parse_holidays(data)) > 0:
        _save_cache(data, country, year)
        return data, "api"

    # Step 3: the API did not work, so try the saved file
    print(f"Trying the saved holiday file for {country} {year} ...")
    data = _load_cache(country, year)
    if len(parse_holidays(data)) > 0:
        # The date the file was last changed = the date it was saved.
        saved_time = datetime.fromtimestamp(os.path.getmtime(_cache_file(country, year)))
        return data, "cache, saved on " + saved_time.strftime("%Y-%m-%d")

    # Step 4: no API and no saved file
    return None, None


def get_holidays(years: list):
    """Return (holidays, source) for DE and US in all given years.

    holidays is a dictionary date -> name, for example
    {"2026-11-26": "Thanksgiving Day (US)"}.
    Returns None if one country and year has no valid data.
    """
    holidays = {}
    source = "api"
    for country in ["DE", "US"]:
        for year in years:
            data, data_source = fetch_holidays(country, year)
            if data is None:
                return None  # fail-safe: no plan with missing holidays
            if data_source != "api":
                source = data_source  # remember that the cache was used
            for day, name in parse_holidays(data).items():
                text = f"{name} ({country})"
                # Some days are holidays in both countries (for example
                # Christmas). Then we join both names.
                if day in holidays:
                    holidays[day] = holidays[day] + " / " + text
                else:
                    holidays[day] = text
    return holidays, source


if __name__ == "__main__":
    print(get_holidays([2026]))
