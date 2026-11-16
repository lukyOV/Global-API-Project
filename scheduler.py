"""scheduler.py: plan the meeting dates and share the inconvenient time fairly.

All times are compared in UTC. UTC has no daylight saving time, so the
different clock change dates in Germany and the US cannot confuse us.
"""
import random
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

# The two sides of the team and their time zones (IANA names).
TIMEZONES = {"DE": "Europe/Berlin", "US": "America/Chicago"}


def meeting_dates(start: date, end: date, weekday: int,
                  holidays: dict) -> tuple[list, list]:
    """Return the meeting dates and the dates skipped because of holidays.

    start, end: first and last day of the period.
    weekday: 0 = Monday ... 6 = Sunday.
    holidays: dictionary "YYYY-MM-DD" -> holiday name (DE and US together).
    Returns (dates, skipped). dates is a list of date objects.
    skipped is a list of (date, holiday name) pairs.
    """
    dates = []
    skipped = []
    day = start
    # Go through the period one day at a time.
    while day <= end:
        if day.weekday() == weekday:
            # The holiday dictionary uses text keys like "2026-11-26".
            day_text = day.isoformat()
            if day_text in holidays:
                skipped.append((day, holidays[day_text]))
            else:
                dates.append(day)
        day = day + timedelta(days=1)
    return dates, skipped


def core_window_utc(day: date, tz_name: str,
                    core: tuple[time, time]) -> tuple[datetime, datetime]:
    """Return the core hours of one side on one day as UTC start and end.

    tz_name: for example "Europe/Berlin".
    core: (start, end) as local times, for example (09:00, 17:00).
    """
    zone = ZoneInfo(tz_name)
    # Build the local start and end, for example 2026-11-12 09:00 in Berlin.
    local_start = datetime.combine(day, core[0], tzinfo=zone)
    local_end = datetime.combine(day, core[1], tzinfo=zone)
    # zoneinfo knows if daylight saving time is active on this day,
    # so the conversion to UTC is always correct.
    return local_start.astimezone(timezone.utc), local_end.astimezone(timezone.utc)


def burden_minutes(start: datetime, end: datetime,
                   window: tuple[datetime, datetime]) -> int:
    """Return how many minutes of a meeting lie outside a core window.

    start, end: begin and end of the meeting (UTC).
    window: (start, end) of the core hours (UTC).
    """
    meeting_length = (end - start).total_seconds() / 60
    # The part inside the window starts at the later start
    # and ends at the earlier end.
    inside_start = max(start, window[0])
    inside_end = min(end, window[1])
    inside = (inside_end - inside_start).total_seconds() / 60
    if inside < 0:
        inside = 0  # the meeting does not touch the window at all
    return int(meeting_length - inside)


def plan_meeting(day: date, duration: int, core: dict,
                 totals: dict, last_side: str) -> dict:
    """Plan one meeting with the fairness rule from US6.

    duration: meeting length in minutes.
    core: {"DE": (start, end), "US": (start, end)} as local times.
    totals: burden minutes so far, {"DE": ..., "US": ...}. Not changed here.
    last_side: the side that carried the last burden ("DE" or "US").
    Returns a meeting dictionary with date, berlin, chicago,
    burden_side ("DE", "US" or None) and burden_min.
    """
    length = timedelta(minutes=duration)
    de_window = core_window_utc(day, TIMEZONES["DE"], core["DE"])
    us_window = core_window_utc(day, TIMEZONES["US"], core["US"])

    # Case 1: the meeting fits into the core hours of both sides.
    # The shared window starts at the later start and ends at the earlier end.
    shared_start = max(de_window[0], us_window[0])
    shared_end = min(de_window[1], us_window[1])
    if shared_end - shared_start >= length:
        start = shared_start
        burden_side = None
        burden_min = 0
    else:
        # Case 2: someone has to carry a burden. Choose the side first.
        if totals["DE"] < totals["US"]:
            burden_side = "DE"           # DE carried less so far
        elif totals["US"] < totals["DE"]:
            burden_side = "US"           # US carried less so far
        elif last_side == "DE":
            burden_side = "US"           # tie: not the side from last time
        else:
            burden_side = "DE"

        if burden_side == "US":
            # "US-early": the meeting ends when the German core hours end.
            start = de_window[1] - length
            burden_min = burden_minutes(start, start + length, us_window)
        else:
            # "DE-late": the meeting starts when the US core hours start.
            start = us_window[0]
            burden_min = burden_minutes(start, start + length, de_window)

    # Show the start time in local time for both sides.
    return {
        "date": day,
        "berlin": start.astimezone(ZoneInfo(TIMEZONES["DE"])),
        "chicago": start.astimezone(ZoneInfo(TIMEZONES["US"])),
        "burden_side": burden_side,
        "burden_min": burden_min,
    }


def build_schedule(dates: list, settings: dict) -> tuple[list, dict, str]:
    """Plan all meetings and add up the burden of each side.

    dates: list of date objects (holidays are already removed).
    settings: dictionary with at least "duration" and "core".
    Returns (schedule, totals, first_side).
    """
    # Draw the side that carries the first burden.
    first_side = random.choice(["DE", "US"])
    # Trick: we pretend the OTHER side carried the last burden.
    # At the start both totals are 0 (a tie), so the tie rule in
    # plan_meeting picks first_side for the first burden.
    if first_side == "DE":
        last_side = "US"
    else:
        last_side = "DE"

    totals = {"DE": 0, "US": 0}
    schedule = []
    for day in dates:
        meeting = plan_meeting(day, settings["duration"], settings["core"],
                               totals, last_side)
        side = meeting["burden_side"]
        if side is not None:
            totals[side] = totals[side] + meeting["burden_min"]
            last_side = side
        schedule.append(meeting)
    return schedule, totals, first_side
