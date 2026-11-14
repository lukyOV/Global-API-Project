"""api_client.py: request public holidays from the Nager.Date API."""
import json
import urllib.error
import urllib.request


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
    return None


if __name__ == "__main__":
    holidays = fetch_holidays("US", 2026)
    if holidays is not None:
        for holiday in holidays:
            print(holiday["date"], holiday["name"])