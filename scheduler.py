"""scheduler.py: plan the meetings and rotate the inconvenient slots."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TZ_DE = "Europe/Berlin"
TZ_US = "America/Chicago"
CORE_START = 9 * 60     # 09:00 in minutes after midnight
CORE_END = 17 * 60      # 17:00
MEETING_MINUTES = 180    # length of every meeting


def generate_meeting_dates(start, end, weekday):
    """Return all dates ("YYYY-MM-DD") with the given weekday from start to end.

    start, end: date objects. weekday: 0 = Monday ... 6 = Sunday.
    """
    dates = []
    day = start
    while day <= end:
        if day.weekday() == weekday:
            dates.append(day.isoformat())
        day = day + timedelta(days=1)
    return dates


def skip_holidays(candidate_dates, de_hols, us_hols):
    """Remove dates that are a public holiday in Germany or the US.

    de_hols, us_hols: holiday dates as "YYYY-MM-DD" (list or dictionary).
    Returns (clean_dates, number_of_skipped_dates).
    """
    clean_dates = []
    skipped = 0
    for day in candidate_dates:
        if day in de_hols or day in us_hols:
            skipped = skipped + 1
        else:
            clean_dates.append(day)
    return clean_dates, skipped


def convert_meeting_time(date_str, time_str):
    """Convert a meeting time given in Berlin time to Chicago time.

    date_str: "YYYY-MM-DD", time_str: "HH:MM" (Berlin time).
    Returns a dictionary with date, berlin and chicago (datetime objects).
    """
    year, month, day = date_str.split("-")
    hour, minute = time_str.split(":")
    berlin = datetime(int(year), int(month), int(day), int(hour), int(minute),
                      tzinfo=ZoneInfo(TZ_DE))
    chicago = berlin.astimezone(ZoneInfo(TZ_US))
    return {"date": date_str, "berlin": berlin, "chicago": chicago}


def off_minutes(start):
    """Return how many minutes of a meeting are outside 09:00-17:00 local time.

    start: local start time of the meeting as a datetime.
    """
    begin = start.hour * 60 + start.minute
    finish = begin + MEETING_MINUTES
    inside = min(finish, CORE_END) - max(begin, CORE_START)
    if inside < 0:
        inside = 0
    return MEETING_MINUTES - inside


def rotate_inconvenient_slot(meeting_list):
    """Alternate the inconvenient meetings between the two sides.

    meeting_list: list of dictionaries from convert_meeting_time.
    The 1st, 3rd, ... inconvenient meeting keeps its time. The 2nd, 4th, ...
    is moved so that the burden goes to the other side (or disappears).
    Returns a new list of meetings.
    """
    result = []
    inconvenient_count = 0
    for meeting in meeting_list:
        berlin = meeting["berlin"]
        chicago = meeting["chicago"]
        de_off = off_minutes(berlin)
        us_off = off_minutes(chicago)

        if de_off == 0 and us_off == 0:
            result.append(meeting)  # convenient for both sides
            continue

        inconvenient_count = inconvenient_count + 1
        if inconvenient_count % 2 == 1:
            result.append(meeting)  # keeps its time
            continue

        new_berlin = berlin
        if chicago.hour * 60 + chicago.minute < CORE_START:
            # US starts too early: start at 09:00 Chicago time
            minutes_later = CORE_START - (chicago.hour * 60 + chicago.minute)
            new_berlin = berlin + timedelta(minutes=minutes_later)
        elif berlin.hour * 60 + berlin.minute + MEETING_MINUTES > CORE_END:
            # Germany ends too late: end at 17:00 Berlin time
            minutes_earlier = (berlin.hour * 60 + berlin.minute
                               + MEETING_MINUTES - CORE_END)
            new_berlin = berlin - timedelta(minutes=minutes_earlier)
        time_str = new_berlin.strftime("%H:%M")
        result.append(convert_meeting_time(meeting["date"], time_str))
    return result


def calculate_workload(meeting_list, skipped=0):
    """Return the extra working hours of each side and the skipped meetings.

    skipped: number of meetings that were removed because of holidays.
    Returns a dictionary with DE_hours, US_hours and skipped_meetings.
    """
    de_minutes = 0
    us_minutes = 0
    for meeting in meeting_list:
        de_minutes = de_minutes + off_minutes(meeting["berlin"])
        us_minutes = us_minutes + off_minutes(meeting["chicago"])
    return {
        "DE_hours": round(de_minutes / 60, 2),
        "US_hours": round(us_minutes / 60, 2),
        "skipped_meetings": skipped,
    }