# Fair Meeting Planner (Team 4)

Global API Project, Introduction to Python Programming.

## Purpose

The Fair Meeting Planner is a command-line tool for the team lead of a team
in Germany and the US Central time zone. It plans a weekly meeting, skips
national public holidays in both countries (Nager.Date API), handles the
different daylight saving dates and shares the inconvenient meeting time
(outside the core hours) fairly between the two sides DE and US.

The program only knows the two sides. It asks for no names and stores no
personal data.

If the API is not reachable, the program uses the last saved holiday file from
the folder `cache/` and the report starts with a warning. If no saved file
exists, it stops with a message and writes no plan.

## How to install and run

- Python 3.9 or newer is needed (for the `zoneinfo` module).
- Only the Python standard library is used. There is nothing else to install.
- On Windows, the time zone database can be missing. If the program says
  "Time zone data is missing", run `pip install tzdata`.
- The Nager.Date API needs no API key and no registration.

Open a terminal in the project folder (the folder with `main.py`) and run:

```
python main.py
```

Start the program from the project folder. The folders `cache/` and `output/`
are created there. Run it once with internet, so the holiday files are saved
for offline use.

Run the tests (each command prints `All tests passed.`, no internet needed):

```
python -m tests.test_api_client
python -m tests.test_scheduler
python -m tests.test_main
```

## How the fair plan works

1. All dates with the chosen weekday are collected. Dates that are a national
   holiday in DE or the US are removed and listed with their name.
2. For every date the program looks for a time inside the core hours of both
   sides. If one exists, nobody carries a burden.
3. If not, one side has to carry it. The side with the lower total so far
   takes it. On a tie, the side that did not carry the last burden takes it.
   The side for the very first burden is drawn at random.
   - US carries: the meeting ends when the German core hours end.
   - DE carries: the meeting starts when the US core hours start.
4. All times are compared in UTC, so the different daylight saving dates
   cannot cause a wrong time.

## Example session

```
Fair Meeting Planner (DE / US Central)
Please do not use names of real people in the meeting name.
Meeting name (Enter = Team meeting): Weekly sync
Start date (YYYY-MM-DD): 2026-11-02
End date (YYYY-MM-DD): 2026-11-30
Weekday of the meeting (for example Thursday): Thursday
Meeting length in minutes (15-240): 90
Core hours DE in Berlin time (Enter = 09:00-17:00):
Core hours US in Chicago time (Enter = 09:00-17:00):

Fair Meeting Plan: Weekly sync
==============================
This plan only knows the two sides DE and US, not single people.

Period:      2026-11-02 to 2026-11-30, every Thursday
Length:      90 minutes
Core hours:  DE 09:00-17:00 (Berlin), US 09:00-17:00 (Chicago)

Date        Berlin  Chicago  Burden  Minutes
--------------------------------------------
2026-11-05  16:00   09:00    DE           30
2026-11-12  15:30   08:30    US           30
2026-11-19  16:00   09:00    DE           30

Skipped because of holidays:
  2026-11-26  Thanksgiving Day (US)

Burden outside core hours
DE: 60 min
US: 30 min
The side for the first burden was drawn at random: DE

The plan was saved in output/plan_2026-11-02_2026-11-30.txt
```

The side for the first burden is random, so another run can start with US.

A complete example report from a real run is in `sample_output.txt`.

## Known limitations

- Only national holidays, no regional ones (for example Corpus Christi)
- Only Europe/Berlin and America/Chicago
- Weekday names must be entered in English
- The meeting length can be 15 to 240 minutes
- The meeting name can have at most 40 characters
- The period can be at most 366 days
- If the dates or core hours do not fit together, all settings are asked again
- Very unusual core hours can move a meeting over midnight for one side.
- Without internet, only countries and years that were loaded once before
  (saved in cache) are available

## Who wrote which module

| Module        | Functions                                                         | Author         |
|---------------|-------------------------------------------------------------------|----------------|
| api_client.py | fetch_holidays, parse_holidays, get_holidays (helpers _cache_file, _save_cache, _load_cache) | Juri Nowottne |
| scheduler.py  | meeting_dates, core_window_utc, burden_minutes, plan_meeting, build_schedule | Daniel Rube |
| main.py       | parse_name, parse_date, parse_weekday, parse_duration, parse_core, ask_until_valid, check_settings, get_settings, main | Brock Marshall |
| report.py     | format_report, save_report (helper _core_text)                    | Brock Marshall |

## Design document

The design (D3, updated in week 6 to match the code) is in
`D3_Design_Document_Team4.docx`.

## Use of AI tools

- An AI assistant (Claude) was used to review language, help formulating and
  creating a graphic on D3.
- AI was used for explanations and code suggestions

