"""report.py: show the meeting plan as a table and save it in a text file."""
import os

from scheduler import off_minutes


def display_report(schedule, workload):
    """Return the meeting plan and the workload as one text (a table).

    schedule: list of meetings (from the scheduler). Every meeting is a
              dictionary with "date", "berlin" and "chicago".
    workload: dictionary from calculate_workload with the keys
              "DE_hours", "US_hours" and "skipped_meetings".
    """
    # We collect the text line by line in this list.
    # At the end, all lines are joined to one text.
    lines = []

    if len(schedule) == 0:
        # No meeting was planned (for example, all dates were holidays).
        lines.append("No meetings in this period.")
    else:
        # Table header. ljust(12) fills the text with spaces up to 12 characters,
        # rjust(10) does the same but puts the spaces in front of the text.
        header = ("Date".ljust(12) + "Berlin".ljust(9) + "Chicago".ljust(9)
                  + "DE extra".rjust(10) + "US extra".rjust(10))
        lines.append(header)
        lines.append("-" * 50)  # a line of 50 dashes

        # One table row for every meeting
        for meeting in schedule:
            date_text = meeting["date"]
            berlin_text = meeting["berlin"].strftime("%H:%M")    # for example "15:00"
            chicago_text = meeting["chicago"].strftime("%H:%M")  # for example "08:00"

            # Minutes outside 09:00-17:00 for each side
            de_minutes = off_minutes(meeting["berlin"])
            us_minutes = off_minutes(meeting["chicago"])
            de_text = str(de_minutes) + " min"
            us_text = str(us_minutes) + " min"

            row = (date_text.ljust(12) + berlin_text.ljust(9) + chicago_text.ljust(9)
                   + de_text.rjust(10) + us_text.rjust(10))
            lines.append(row)

    # Summary of the workload below the table
    lines.append("")
    lines.append("Workload (hours outside 09:00-17:00 local time)")
    lines.append("Germany: " + str(workload["DE_hours"]) + " h")
    lines.append("US: " + str(workload["US_hours"]) + " h")
    lines.append("Meetings skipped because of holidays: "
                 + str(workload["skipped_meetings"]))

    # "\n" is a line break. join puts all lines together in one text.
    return "\n".join(lines)


def save_report(content, filename):
    """Write the report text to a new file. Return True if it worked.

    The function never overwrites an existing file.
    """
    try:
        # Create the folder (for example "output") if it does not exist yet.
        folder = os.path.dirname(filename)
        if folder != "":
            os.makedirs(folder, exist_ok=True)

        # Mode "x" means: create a new file. If the file already exists,
        # Python raises a FileExistsError, so nothing is overwritten.
        with open(filename, "x", encoding="utf-8") as file:
            file.write(content)
        return True

    except FileExistsError:
        # This block must stand first, because FileExistsError is a special
        # kind of OSError.
        print("The file " + filename + " already exists. It was not overwritten.")
        return False

    except OSError:
        # Any other problem with files, for example no permission.
        print("The report could not be saved. Check the folder and your rights.")
        return False