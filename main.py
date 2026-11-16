"""main.py: ask for the meeting settings and plan fair meetings."""
from datetime import datetime
from zoneinfo import ZoneInfoNotFoundError

from api_client import get_holidays
from report import format_report, save_report
from scheduler import build_schedule, meeting_dates

# The weekday number is the position in this list (monday = 0, thursday = 3).
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday"]

MAX_DAYS = 366        # a longer period would need too many API requests
MIN_DURATION = 15     # shortest meeting in minutes (US1)
MAX_DURATION = 240    # longest meeting in minutes (US1)
DEFAULT_CORE = "09:00-17:00"
DEFAULT_NAME = "Team meeting"
MAX_NAME_LENGTH = 40


# ---------------------------------------------------------------------------
# Parse functions. Each one gets the text the user typed and returns
# (value, error). If the text is fine, error is None. If not, value is None
# and error says what is wrong.
# ---------------------------------------------------------------------------

def parse_name(text: str):
    """Return the meeting name. Empty text means the default name."""
    name = text.strip()
    if name == "":
        return DEFAULT_NAME, None  # the user only pressed Enter
    if len(name) > MAX_NAME_LENGTH:
        return None, ("The name can have at most " + str(MAX_NAME_LENGTH)
                      + " characters.")
    return name, None


def parse_date(text: str):
    """Turn "2026-11-02" into a date. Impossible dates like 2026-02-30 fail."""
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").date(), None
    except ValueError:
        return None, "A date must exist and look like 2026-11-02."


def parse_weekday(text: str):
    """Turn "Thursday" into 3."""
    name = text.strip().lower()
    if name not in WEEKDAYS:
        return None, "The weekday must be one of: " + ", ".join(WEEKDAYS) + "."
    return WEEKDAYS.index(name), None


def parse_duration(text: str):
    """Turn "90" into 90. Only whole minutes from 15 to 240 are allowed."""
    try:
        minutes = int(text.strip())
    except ValueError:
        return None, "The length must be a whole number of minutes, for example 90."
    if minutes < MIN_DURATION or minutes > MAX_DURATION:
        return None, ("The length must be between " + str(MIN_DURATION)
                      + " and " + str(MAX_DURATION) + " minutes.")
    return minutes, None


def parse_core(text: str):
    """Turn "09:00-17:00" into (09:00, 17:00). Empty text means the default."""
    text = text.strip()
    if text == "":
        text = DEFAULT_CORE  # the user only pressed Enter
    if text.count("-") != 1:
        return None, "Core hours must look like 09:00-17:00."
    start_text, end_text = text.split("-")
    try:
        # strptime rejects impossible times like 25:00
        start = datetime.strptime(start_text.strip(), "%H:%M").time()
        end = datetime.strptime(end_text.strip(), "%H:%M").time()
    except ValueError:
        return None, "Core hours must look like 09:00-17:00 (00:00 to 23:59)."
    if start >= end:
        return None, "The start of the core hours must be before the end."
    return (start, end), None


# ---------------------------------------------------------------------------
# Asking and checking
# ---------------------------------------------------------------------------

def ask_until_valid(prompt: str, parse):
    """Ask the same question until parse() accepts the answer. Return the value."""
    while True:
        value, error = parse(input(prompt))
        if error is None:
            return value
        # Tell the user why the answer was rejected, then ask again.
        print("Error: " + error)


def check_settings(settings: dict):
    """Check the rules between the inputs. Return an error message or None."""
    if settings["start"] > settings["end"]:
        return "The start date must be before or on the end date."
    if (settings["end"] - settings["start"]).days > MAX_DAYS:
        return "The period can be at most " + str(MAX_DAYS) + " days long."
    # Each side's core hours must be at least as long as the meeting.
    for side in ["DE", "US"]:
        start, end = settings["core"][side]
        core_minutes = (end.hour * 60 + end.minute) - (start.hour * 60 + start.minute)
        if core_minutes < settings["duration"]:
            return ("The core hours of " + side + " are shorter than the meeting ("
                    + str(core_minutes) + " < " + str(settings["duration"]) + " min).")
    return None


def get_settings() -> dict:
    """Ask for all settings. Ask everything again if they do not fit together."""
    while True:
        settings = {
            "name": ask_until_valid(
                "Meeting name (Enter = " + DEFAULT_NAME + "): ", parse_name),
            "start": ask_until_valid("Start date (YYYY-MM-DD): ", parse_date),
            "end": ask_until_valid("End date (YYYY-MM-DD): ", parse_date),
            "weekday": ask_until_valid(
                "Weekday of the meeting (for example Thursday): ", parse_weekday),
            "duration": ask_until_valid(
                "Meeting length in minutes (" + str(MIN_DURATION) + "-"
                + str(MAX_DURATION) + "): ", parse_duration),
            "core": {
                "DE": ask_until_valid(
                    "Core hours DE in Berlin time (Enter = 09:00-17:00): ", parse_core),
                "US": ask_until_valid(
                    "Core hours US in Chicago time (Enter = 09:00-17:00): ", parse_core),
            },
        }
        error = check_settings(settings)
        if error is None:
            return settings
        print("Error: " + error)
        print("Please enter the settings again.\n")


# ---------------------------------------------------------------------------
# Main program (the five steps of Figure 1 in the design document)
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the whole program, step by step."""
    print("Fair Meeting Planner (DE / US Central)")
    # The meeting name is free text, so we remind the user not to use
    # real names of people (privacy, see D3).
    print("Please do not use names of real people in the meeting name.")

    # Step 1 and 2: input and checks
    settings = get_settings()

    # Step 3: holidays. If the period goes over New Year, we need two years.
    years = list(range(settings["start"].year, settings["end"].year + 1))
    result = get_holidays(years)
    if result is None:
        # Fail-safe (US4): a wrong plan is worse than no plan.
        print("Holiday data is missing and no saved file exists. No plan was written.")
        return
    holidays, source = result

    # Step 4: dates without holidays, then the fair schedule
    dates, skipped = meeting_dates(settings["start"], settings["end"],
                                   settings["weekday"], holidays)
    try:
        schedule, totals, first_side = build_schedule(dates, settings)
    except ZoneInfoNotFoundError:
        # Happens on Windows if the time zone database is missing.
        print("Time zone data is missing. Install it with: pip install tzdata")
        return

    # Step 5: show the report first, so it stays on screen even if saving fails
    text = format_report(schedule, totals, skipped, source, first_side, settings)
    print()
    print(text)
    print()

    # The program builds the file name itself, inside the folder "output".
    path = "output/plan_" + str(settings["start"]) + "_" + str(settings["end"]) + ".txt"
    if save_report(text, path):
        print("The plan was saved in " + path)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or end of input: a short message instead of a stack trace
        print("\nThe program was stopped.")
