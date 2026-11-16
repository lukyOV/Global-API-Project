"""report.py: build the meeting plan as text and save it in a file."""
import os


# Weekday names for the header (monday = 0, ..., sunday = 6)
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                 "Saturday", "Sunday"]


def _core_text(core: tuple) -> str:
    """Turn (09:00, 17:00) into the text "09:00-17:00"."""
    return core[0].strftime("%H:%M") + "-" + core[1].strftime("%H:%M")


def format_report(schedule: list, totals: dict, skipped: list,
                  source: str, first_side: str, settings: dict) -> str:
    """Return the whole report as one text.

    schedule: list of meeting dictionaries from build_schedule.
    totals: {"DE": minutes, "US": minutes}.
    skipped: list of (date, holiday name) pairs.
    source: "api" or a text like "cache, saved on 2026-11-16".
    first_side: the side that was drawn for the first burden.
    settings: the user's settings (name, start, end, weekday, duration, core).
    """
    # We collect the report line by line and join the lines at the end.
    lines = []

    # US4: if the holidays come from the cache, the report starts with a warning.
    if source != "api":
        lines.append("Holiday data from " + source + ". It may be outdated.")
        lines.append("")

    # Title with the meeting name, underlined with "=" in the same length
    title = "Fair Meeting Plan: " + settings["name"]
    lines.append(title)
    lines.append("=" * len(title))
    lines.append("This plan only knows the two sides DE and US, not single people.")
    lines.append("")

    # The settings, so a reader of the file knows what the plan is based on
    weekday = WEEKDAY_NAMES[settings["weekday"]]
    lines.append("Period:      " + settings["start"].isoformat() + " to "
                 + settings["end"].isoformat() + ", every " + weekday)
    lines.append("Length:      " + str(settings["duration"]) + " minutes")
    lines.append("Core hours:  DE " + _core_text(settings["core"]["DE"])
                 + " (Berlin), US " + _core_text(settings["core"]["US"]) + " (Chicago)")
    lines.append("")

    if len(schedule) == 0:
        lines.append("No meetings in this period.")
    else:
        # ljust(12) fills a text with spaces up to 12 characters (left aligned),
        # rjust(8) puts the spaces in front (right aligned).
        lines.append("Date".ljust(12) + "Berlin".ljust(8) + "Chicago".ljust(9)
                     + "Burden".ljust(8) + "Minutes".rjust(7))
        lines.append("-" * 44)
        for meeting in schedule:
            # None means nobody carries a burden in this meeting.
            side = meeting["burden_side"]
            if side is None:
                side = "nobody"
            row = (meeting["date"].isoformat().ljust(12)
                   + meeting["berlin"].strftime("%H:%M").ljust(8)
                   + meeting["chicago"].strftime("%H:%M").ljust(9)
                   + side.ljust(8)
                   + str(meeting["burden_min"]).rjust(7))
            lines.append(row)

    # Holidays that removed a meeting, with their names (US3)
    lines.append("")
    if len(skipped) == 0:
        lines.append("Skipped because of holidays: none")
    else:
        lines.append("Skipped because of holidays:")
        for day, name in skipped:
            lines.append("  " + day.isoformat() + "  " + name)

    # Summary of the burden of both sides (US6)
    lines.append("")
    lines.append("Burden outside core hours")
    lines.append("DE: " + str(totals["DE"]) + " min")
    lines.append("US: " + str(totals["US"]) + " min")
    lines.append("The side for the first burden was drawn at random: " + first_side)

    # "\n" is a line break. join puts all lines together into one text.
    return "\n".join(lines)


def save_report(text: str, path: str) -> bool:
    """Write the report to path. Ask before overwriting. Return True if saved."""
    # If the file exists already, ask the user first (US7).
    if os.path.exists(path):
        answer = input("The file " + path + " exists. Overwrite it? (y/n): ")
        if answer.strip().lower() != "y":
            print("The file was not changed.")
            return False

    try:
        # Create the folder (for example "output") if it does not exist yet.
        folder = os.path.dirname(path)
        if folder != "":
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        return True
    except OSError:
        # For example no permission. The plan is still on the screen.
        print("The report could not be saved. The plan is shown above.")
        return False
