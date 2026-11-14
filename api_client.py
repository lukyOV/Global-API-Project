"""api_client.py: request public holidays from the Nager.Date API."""
import json
import urllib.error
import urllib.request

# Adapted from the starter code of the Global API Project
def fetch_holidays(country, year):
    """Return the list of holidays for a country and year, or None on error."""
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        print(f"The service answered with an error: {error.code}")
    except urllib.error.URLError:
        print("No connection to the service. Check your internet access.")
    except json.JSONDecodeError:
        print("The service sent data that is not valid JSON.")
    except TimeoutError:
        print("The service did not respond in time.")
    return None



def save_holidays(holidays, country, year):
    """Save the holiday list to a JSON file"""
    filename = f"holidays_{country}_{year}.json"
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(holidays, file, indent=2)



def load_holidays(country, year):
    """Return the saved holiday list for a country and year, or None."""
    filename = f"holidays_{country}_{year}.json"
    try:
        with open(filename, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return None



def get_holidays(country, year):
    """Return holidays for a country and year, from the API or a saved file."""
    holidays = fetch_holidays(country, year)
    if holidays is not None:
        save_holidays(holidays, country, year)
        return holidays

    print("API not available. Trying the saved file...")
    holidays = load_holidays(country, year)
    if holidays is not None:
        print("Warning: using saved data. It may be outdated.")
        return holidays

    print(f"No saved holidays for {country} {year}. Cannot plan without them.")
    return None



def parse_holidays(json_data):
    """Return a list of holiday dates from the API response."""
    dates = []
    if json_data is None:
        return dates
    for holiday in json_data:
        try:
            dates.append(holiday["date"])
        except (KeyError, TypeError):
            pass
    return dates



if __name__ == "__main__":
    daten = get_holidays("DE", 2026)
    print(parse_holidays(daten))
