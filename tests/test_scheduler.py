"""Tests for scheduler.py. The values come from the user stories in D3."""
from datetime import date, time

from scheduler import (build_schedule, burden_minutes, core_window_utc,
                       meeting_dates, plan_meeting)

CORE = {"DE": (time(9, 0), time(17, 0)), "US": (time(9, 0), time(17, 0))}
ZERO = {"DE": 0, "US": 0}

# --- meeting_dates (US1, US3) ---
holidays = {"2026-11-26": "Thanksgiving Day (US)"}
dates, skipped = meeting_dates(date(2026, 11, 2), date(2026, 11, 30), 3, holidays)
assert dates == [date(2026, 11, 5), date(2026, 11, 12), date(2026, 11, 19)]
assert skipped == [(date(2026, 11, 26), "Thanksgiving Day (US)")]
# End before start gives no dates
assert meeting_dates(date(2026, 11, 30), date(2026, 11, 2), 3, {}) == ([], [])

# --- core_window_utc (US5: 7-hour and 6-hour gap) ---
# 2026-11-12: Berlin is UTC+1, Chicago is UTC-6 -> gap 7 hours
de = core_window_utc(date(2026, 11, 12), "Europe/Berlin", CORE["DE"])
us = core_window_utc(date(2026, 11, 12), "America/Chicago", CORE["US"])
assert (us[0] - de[0]).total_seconds() / 3600 == 7
# 2026-10-28: Germany has changed its clocks, the US not yet -> gap 6 hours
de = core_window_utc(date(2026, 10, 28), "Europe/Berlin", CORE["DE"])
us = core_window_utc(date(2026, 10, 28), "America/Chicago", CORE["US"])
assert (us[0] - de[0]).total_seconds() / 3600 == 6

# --- burden_minutes ---
# window 16:00-20:00 UTC, meeting 15:30-17:00 UTC -> 30 minutes outside
day_window = core_window_utc(date(2026, 11, 12), "UTC", (time(16, 0), time(20, 0)))
start, _ = core_window_utc(date(2026, 11, 12), "UTC", (time(15, 30), time(17, 0)))
end, _ = core_window_utc(date(2026, 11, 12), "UTC", (time(17, 0), time(18, 0)))
assert burden_minutes(start, end, day_window) == 30
assert burden_minutes(day_window[0], day_window[1], day_window) == 0

# --- plan_meeting (US6) ---
# Shared slot: 90 minutes on 2026-10-28 -> 15:00 Berlin / 09:00 Chicago, no burden
m = plan_meeting(date(2026, 10, 28), 90, CORE, ZERO, "DE")
assert m["berlin"].strftime("%H:%M") == "15:00"
assert m["chicago"].strftime("%H:%M") == "09:00"
assert m["burden_side"] is None and m["burden_min"] == 0

# Tie, DE carried last -> US carries: 15:30 Berlin / 08:30 Chicago, 30 min
m = plan_meeting(date(2026, 11, 12), 90, CORE, ZERO, "DE")
assert m["berlin"].strftime("%H:%M") == "15:30"
assert m["chicago"].strftime("%H:%M") == "08:30"
assert m["burden_side"] == "US" and m["burden_min"] == 30

# Tie, US carried last -> DE carries: 16:00 Berlin / 09:00 Chicago, 30 min (US5 too)
m = plan_meeting(date(2026, 11, 12), 90, CORE, ZERO, "US")
assert m["berlin"].strftime("%H:%M") == "16:00"
assert m["chicago"].strftime("%H:%M") == "09:00"
assert m["burden_side"] == "DE" and m["burden_min"] == 30

# Unequal totals: the side with less burden carries, even if it carried last
m = plan_meeting(date(2026, 11, 12), 90, CORE, {"DE": 60, "US": 30}, "US")
assert m["burden_side"] == "US"

# --- build_schedule: the fairness promise of US6 ---
# Run it many times, because the first side is random.
days = meeting_dates(date(2026, 11, 2), date(2027, 3, 31), 3, {})[0]
for _ in range(20):
    settings = {"duration": 120, "core": CORE}
    schedule, totals, first_side = build_schedule(days, settings)
    biggest = max(meeting["burden_min"] for meeting in schedule)
    assert abs(totals["DE"] - totals["US"]) <= biggest
    # The first meeting with a burden goes to the drawn side
    first = [m for m in schedule if m["burden_side"] is not None][0]
    assert first["burden_side"] == first_side

print("All tests passed.")
