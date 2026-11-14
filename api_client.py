"""api_client.py: get public holidays from the Nager.Date API (with cache)."""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime

CACHE_FOLDER = "cache"


def save_holidays(data, country, year):
    """Save the answer of the API in the cache folder."""
    os.makedirs(CACHE_FOLDER, exist_ok=True)
    filename = f"{CACHE_FOLDER}/holidays_{country}_{year}.json"
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_holidays(country, year):
    """Return the saved answer from the cache folder, or None."""
    filename = f"{CACHE_FOLDER}/holidays_{country}_{year}.json"
    try:
        with open(filename, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return None


def parse_holidays(data):
    """Return a dictionary date -> name with only the national holidays."""
    holidays = {}
    if data is None:
        return holidays
    for entry in data:
        try:
            if entry["global"] == True:
                holidays[entry["date"]] = entry["name"]
        except (KeyError, TypeError):
            pass  # entry has a missing field, so we skip it
    return holidays


# fetch_holidays is based on the starter code in Appendix A of the project
# description, changed to request holidays from Nager.Date.
def fetch_holidays(country, year):
    """Return (data, source) for one country and year, or (None, None).

    source is "api" or a text with the date the cache file was saved.
    """
    # Step 1: ask the API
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

    # Step 2: if the answer has national holidays, save it and use it
    if len(parse_holidays(data)) > 0:
        save_holidays(data, country, year)
        return data, "api"

    # Step 3: the API did not work, so try the saved file
    print(f"Trying the saved file for {country} {year}...")
    data = load_holidays(country, year)
    if len(parse_holidays(data)) > 0:
        filename = f"{CACHE_FOLDER}/holidays_{country}_{year}.json"
        saved_time = datetime.fromtimestamp(os.path.getmtime(filename))
        saved_date = saved_time.strftime("%Y-%m-%d")
        return data, f"cache, saved on {saved_date}"

    # Step 4: no API and no saved file
    return None, None


def get_holidays(years):
    """Return (holidays, source) for DE and US in all given years.

    holidays is a dictionary date -> name. Returns None if one country
    and year has no valid data.
    """
    holidays = {}
    source = "api"
    for country in ["DE", "US"]:
        for year in years:
            data, data_source = fetch_holidays(country, year)
            if data is None:
                return None
            if data_source != "api":
                source = data_source
            for date, name in parse_holidays(data).items():
                text = f"{name} ({country})"
                if date in holidays:
                    holidays[date] = holidays[date] + " / " + text
                else:
                    holidays[date] = text
    return holidays, source


if __name__ == "__main__":
    print(get_holidays([2026]))