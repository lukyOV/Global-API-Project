from datetime import date
from scheduler import (generate_meeting_dates, skip_holidays,
                       convert_meeting_time, rotate_inconvenient_slot,
                       calculate_workload, off_minutes)

days = generate_meeting_dates(date(2026, 11, 2), date(2026, 11, 30), 3)
assert days == ["2026-11-05", "2026-11-12", "2026-11-19", "2026-11-26"]
assert generate_meeting_dates(date(2026, 11, 30), date(2026, 11, 2), 3) == []

clean, count = skip_holidays(days, {}, {"2026-11-26": "Thanksgiving"})
assert clean == ["2026-11-05", "2026-11-12", "2026-11-19"] and count == 1

# 7-hour gap and 6-hour gap
assert convert_meeting_time("2026-11-12", "16:00")["chicago"].strftime("%H:%M") == "09:00"
assert convert_meeting_time("2026-10-28", "16:00")["chicago"].strftime("%H:%M") == "10:00"

# 15:00 Berlin is 08:00 Chicago, so the US starts 60 minutes too early
meetings = [convert_meeting_time(day, "15:00") for day in days]
assert off_minutes(meetings[0]["chicago"]) == 60
rotated = rotate_inconvenient_slot(meetings)
assert rotated[0]["chicago"].strftime("%H:%M") == "08:00"   # keeps its time
assert rotated[1]["chicago"].strftime("%H:%M") == "09:00"   # moved
assert calculate_workload(rotated, 1) == {"DE_hours": 0.0, "US_hours": 2.0,
                                          "skipped_meetings": 1}
print("All tests passed.")