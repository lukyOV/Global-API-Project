# Fair Meeting Planner (Team 4)

Global API Project, Introduction to Python Programming.

## Purpose

The Fair Meeting Planner is a command-line tool for the team lead of a team
in Germany and the US Central time zone. It plans a weekly meeting, skips
public holidays in both countries (Nager.Date API), handles the different
daylight saving dates, and shows how much inconvenient meeting time
(outside 09:00-17:00 local time) each side carries.

If the API is not reachable, the program uses the last saved holiday file from
the folder `cache/` and shows a warning. If no saved file exists, it stops with
a message and writes no plan.

## How to install and run

- Python 3 is needed (the `zoneinfo` module needs Python 3.9 or newer).
- Only the Python standard library is used. There is nothing else to install.
- On Windows, the time zone database can be missing. If the program says
  "Time zone data is missing", run `pip install tzdata`.
- The Nager.Date API needs no API key and no registration.

Open a terminal in the project folder (the folder with `main.py`) and run:

```
python main.py
```

Start the program from the project folder. The folders `cache/` and `output/`
are created there.

Run the tests (each command prints `All tests passed.`):

```
python -m tests.test_api_client
python -m tests.test_scheduler
python -m tests.test_main
```

## Example session

```
Start date (YYYY-MM-DD): 2026-11-02
End date (YYYY-MM-DD): 2026-11-30
Weekday of the meeting (for example Thursday): Thursday
Meeting time in Berlin time (HH:MM): 15:00
Team members as name:country, separated by commas
(for example DE_Member_1:DE, US_Member_1:US): DE_Member_1:DE, US_Member_1:US

Fair Meeting Plan
Period: 2026-11-02 to 2026-11-30, every Thursday
Requested time: 15:00 Berlin time
Team: DE_Member_1 (DE), US_Member_1 (US)

Date        Berlin   Chicago    DE extra  US extra
--------------------------------------------------
2026-11-16  15:00    08:00        60 min    60 min
2026-11-23  16:00    09:00       120 min     0 min
2026-11-30  15:00    08:00        60 min    60 min
2026-12-07  16:00    09:00       120 min     0 min
2026-12-14  15:00    08:00        60 min    60 min
2026-12-21  16:00    09:00       120 min     0 min
2026-12-28  15:00    08:00        60 min    60 min
2027-01-04  16:00    09:00       120 min     0 min
2027-01-11  15:00    08:00        60 min    60 min
2027-01-25  16:00    09:00       120 min     0 min
2027-02-01  15:00    08:00        60 min    60 min
2027-02-08  16:00    09:00       120 min     0 min
2027-02-22  15:00    08:00        60 min    60 min
2027-03-01  16:00    09:00       120 min     0 min
2027-03-08  15:00    08:00        60 min    60 min
2027-03-15  14:00    08:00         0 min    60 min

Workload (hours outside 09:00-17:00 local time)
Germany: 22.0 h
US: 9.0 h
Meetings skipped because of holidays: 2

The plan was saved in output/plan_2026-11-16_2027-03-16_2.txt

The meeting on 26 November 2026 is skipped because it is Thanksgiving in the US.

## Known limitations

- Only national holidays, no regional ones
- Only Europe/Berlin and America/Chicago
- The meeting time is entered in Berlin time
- Every meeting is 180 minutes long
- Weekday names must be entered in English
- The period can be at most 366 days
- Without internet, only countries and years that were loaded once before
  (saved in `cache/`) are available

## Who wrote which module

| Module        | Purpose                                              | Author         |
|---------------|------------------------------------------------------|----------------|
| api_client.py | Get public holidays from the API, cache, parsing     | Juri Nowottne  |
| scheduler.py  | Meeting dates, time conversion, rotation, workload   | Daniel Rube    |
| main.py       | User input, input check, main program                | Brock Marshall |
| report.py     | Table output and saving the report                   | Brock Marshall |

## Use of AI tools

- An AI assistant (Claude) was used to review language, help formulating and
  creating a graphic on D3.
- AI was used for explanations and code suggestions in `api_client.py`,
  `scheduler.py`, `main.py`, `report.py` and the tests. All team members can
  explain the code.