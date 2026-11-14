"""api_client.py: get public holidays from the Nager.Date API (with cache)."""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime

CACHE_DIR = "cache"


def cache_path(country, year):
    """Return the path of the cache file for a country and year."""
    return os.path.join(CACHE_DIR, f"holidays_{country}_{year}.json")


def save_holidays(data, country, year):
    """Save the raw API answer to the cache folder."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(cache_path(country, year), "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_holidays(country, year):
    """Return the cached API answer for a country and year, or None."""
    try:
        with open(cache_path(country, year), encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


# fetch_holidays is based on the starter code in Appendix A of the project
# description, changed to request holidays from Nager.Date.
def fetch_holidays(country, year):
    """Return (data, source) for one country and year, or (None, None).

    source is "api" or a text that says when the cache file was saved.
    """
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"
    data = None
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        print(f"The service answered with an error: {error.code}")
    except urllib.error.URLError:
        print("No connection to the service. Check your internet access.")
    except TimeoutError:
        print("The service took too long to answer.")
    except json.JSONDecodeError:
        print("The service sent data that is not valid JSON.")

    # An answer without any national holiday counts as a failure.
    if data is not None and len(parse_holidays(data)) > 0:
        save_holidays(data, country, year)
        return data, "api"

    print(f"Trying the saved file for {country} {year}...")
    data = load_holidays(country, year)
    if data is not None and len(parse_holidays(data)) > 0:
        saved = datetime.fromtimestamp(os.path.getmtime(cache_path(country, year)))
        return data, "cache, saved on " + saved.strftime("%Y-%m-%d")
    return None, None


def parse_holidays(data):
    """Return a dict date -> name with only the national holidays."""
    holidays = {}
    if not isinstance(data, list):
        return holidays
    for entry in data:
        if not isinstance(entry, dict):
            continue
        national = entry.get("global", entry.get("nationalHoliday"))
        if national is True and "date" in entry and "name" in entry:
            holidays[entry["date"]] = entry["name"]
    return holidays


def get_holidays(years):
    """Return (holidays, source) for DE and US in all given years.

    Returns None if any country and year has no valid data.
    """
    holidays = {}
    source = "api"
    for country in ("DE", "US"):
        for year in years:
            data, data_source = fetch_holidays(country, year)
            if data is None:
                return None
            if data_source != "api":
                source = data_source
            for date, name in parse_holidays(data).items():
                label = f"{name} ({country})"
                if date in holidays:
                    holidays[date] = holidays[date] + " / " + label
                else:
                    holidays[date] = label
    return holidays, source


if __name__ == "__main__":
    print(get_holidays([2026]))