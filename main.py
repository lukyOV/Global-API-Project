"""main.py: ask the user for the meeting setup and plan fair meetings."""
import os
from datetime import datetime
from zoneinfo import ZoneInfoNotFoundError

from api_client import get_holidays
from report import display_report, save_report
from scheduler import (generate_meeting_dates, skip_holidays, convert_meeting_time,
                       rotate_inconvenient_slot, calculate_workload)

# The weekday number is the position in this list (monday = 0, thursday = 3).
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday"]

# The supported country codes and their time zones.
TIMEZONES = {"DE": "Europe/Berlin", "US": "America/Chicago"}

# A longer period would need too many API requests.
MAX_DAYS = 366


def get_user_input():
    """Ask the user for the meeting setup and return the raw answers.

    The answers are still plain text. They are checked in validate_input.
    """
    print("Fair Meeting Planner")
    print("Use made-up names or roles (for example DE_Member_1), no real names.")

    answers = {}
    answers["start"] = input("Start date (YYYY-MM-DD): ")
    answers["end"] = input("End date (YYYY-MM-DD): ")
    answers["weekday"] = input("Weekday of the meeting (for example Thursday): ")
    answers["time"] = input("Meeting time in Berlin time (HH:MM): ")
    answers["team"] = input("Team members as name:country, separated by commas\n"
                            "(for example DE_Member_1:DE, US_Member_1:US): ")
    return answers


def validate_input(input_dict):
    """Check the answers of the user.

    Returns two values: (clean_input, error_message)
    - Everything is fine: clean_input is a dictionary, error_message is None.
    - Something is wrong: clean_input is None, error_message tells what.
    """
    # --- 1. Start date ---
    # strptime turns a text into a date. It raises a ValueError if the text
    # does not match the format "%Y-%m-%d" (year-month-day).
    try:
        start = datetime.strptime(input_dict["start"].strip(), "%Y-%m-%d").date()
    except ValueError:
        return None, "The start date must look like 2026-11-02."

    # --- 2. End date ---
    try:
        end = datetime.strptime(input_dict["end"].strip(), "%Y-%m-%d").date()
    except ValueError:
        return None, "The end date must look like 2026-11-30."

    # --- 3. Is the period correct? ---
    if start > end:
        return None, "The start date must be before or on the end date."
    if (end - start).days > MAX_DAYS:
        return None, "The period can be at most " + str(MAX_DAYS) + " days long."

    # --- 4. Weekday ---
    # lower() turns "Thursday" into "thursday", so capital letters do not matter.
    weekday_text = input_dict["weekday"].strip().lower()
    if weekday_text not in WEEKDAYS:
        return None, "The weekday must be one of: " + ", ".join(WEEKDAYS) + "."

    # --- 5. Meeting time ---
    try:
        meeting_time = datetime.strptime(input_dict["time"].strip(), "%H:%M")
    except ValueError:
        return None, "The time must look like 15:00."

    # --- 6. Team members ---
    # The answer looks like "DE_Member_1:DE, US_Member_1:US".
    # split(",") cuts it into the parts "DE_Member_1:DE" and " US_Member_1:US".
    team = []
    for part in input_dict["team"].split(","):
        part = part.strip()
        if part == "":
            continue  # ignore empty parts, for example after a last comma

        if ":" not in part:
            return None, '"' + part + '" must look like name:country.'

        # Cut the part at the first colon into name and country code.
        name, country = part.split(":", 1)
        name = name.strip()
        country = country.strip().upper()  # "de" becomes "DE"

        if name == "":
            return None, "Every team member needs a name."
        if country not in TIMEZONES:
            codes = ", ".join(TIMEZONES)  # "DE, US"
            return None, "Country code " + country + " is not supported. Use: " + codes + "."

        team.append({"name": name,
                     "country": country,
                     "timezone": TIMEZONES[country]})

    if len(team) == 0:
        return None, "Please enter at least one team member."

    # --- Everything is fine: return the cleaned input ---
    clean = {
        "start": start,                                  # a date
        "end": end,                                      # a date
        "weekday": WEEKDAYS.index(weekday_text),         # a number, 0-6
        "time": meeting_time.strftime("%H:%M"),          # for example "09:30"
        "team": team,                                    # list of dictionaries
    }
    return clean, None


def main():
    """Run the whole program, step by step."""

    # Step 1 and 2: ask the user until the input is valid
    while True:
        answers = get_user_input()
        clean, error = validate_input(answers)
        if error is None:
            break  # the input is fine, leave the loop
        print("Error: " + error)
        print("Please try again.\n")

    # Step 3: get the public holidays of Germany and the US.
    # If the period goes over New Year, we need two years.
    years = list(range(clean["start"].year, clean["end"].year + 1))
    result = get_holidays(years)
    if result is None:
        # No API and no saved file: we do not plan with wrong data.
        print("Holiday data is missing and no saved file exists. No plan was written.")
        return
    holidays, source = result  # source is "api" or a text about the saved file

    # Step 4: calculate the schedule
    try:
        # all dates with the chosen weekday
        dates = generate_meeting_dates(clean["start"], clean["end"], clean["weekday"])
        # remove the holidays (holidays contains DE and US together)
        dates, skipped = skip_holidays(dates, holidays, holidays)
        # calculate Berlin and Chicago time for every date
        meetings = []
        for day in dates:
            meetings.append(convert_meeting_time(day, clean["time"]))
        # share the inconvenient meetings between the two sides
        meetings = rotate_inconvenient_slot(meetings)
    except ZoneInfoNotFoundError:
        print("Time zone data is missing. Install it with: pip install tzdata")
        return
    workload = calculate_workload(meetings, skipped)

    # Step 5: write the report text. First a short header ...
    weekday_name = WEEKDAYS[clean["weekday"]].capitalize()  # "Thursday"
    header_lines = []
    header_lines.append("Fair Meeting Plan")
    header_lines.append("Period: " + str(clean["start"]) + " to " + str(clean["end"])
                        + ", every " + weekday_name)
    header_lines.append("Requested time: " + clean["time"] + " Berlin time")

    member_texts = []
    for member in clean["team"]:
        member_texts.append(member["name"] + " (" + member["country"] + ")")
    header_lines.append("Team: " + ", ".join(member_texts))

    # ... a warning if the holidays did not come directly from the API ...
    if source != "api":
        header_lines.append("WARNING: holiday data comes from the " + source
                            + ". It may be outdated.")

    # ... then the table from report.py
    table = display_report(meetings, workload)
    content = "\n".join(header_lines) + "\n\n" + table

    print()
    print(content)

    # Step 6: save the report in the folder "output".
    # If the file name exists already, we add _2, _3, ... so nothing is overwritten.
    base = "output/plan_" + str(clean["start"]) + "_" + str(clean["end"])
    filename = base + ".txt"
    number = 2
    while os.path.exists(filename):
        filename = base + "_" + str(number) + ".txt"
        number = number + 1

    if save_report(content, filename):
        print("\nThe plan was saved in " + filename)


if __name__ == "__main__":
    main()