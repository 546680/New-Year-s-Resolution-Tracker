# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# My plan:
#

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY

# -------- Level 1 --------
# How many different days have a check in for this resolution.
def days_done(checkins, resolution):
    unique_days = set()
    for checkin_date, checkin_res in checkins:
        if checkin_res == resolution:
            unique_days.add(checkin_date)
    return len(unique_days)

# -------- Level 2 --------
# (longest, current) streak of days in a row. A missed day breaks it.
def daily_streaks(checkins, resolution, today):
    days = sorted({
        date.fromisoformat(checkin_date)
        for checkin_date, checkin_res in checkins
        if checkin_res == resolution
    })
    if not days:
        return (0, 0)

    longest = 1
    current = 1

    for i in range(1, len(days)):
        if days[i] == days[i - 1] + timedelta(days=1):
            current += 1
            if current > longest:
                longest = current
        else:
            current = 1

    today_date = date.fromisoformat(today)
    yesterday = today_date - timedelta(days=1)
    if days[-1] < yesterday:
        current = 0

    return (longest, current)

# -------- Level 3 --------
# Same as Level 2, with one freeze per calendar month.
def freeze_streaks(checkins, resolution, today):
    days = {
        date.fromisoformat(checkin_date)
        for checkin_date, checkin_res in checkins
        if checkin_res == resolution
    }
    if not days:
        return (0, 0)

    today_date = date.fromisoformat(today)
    days = {day for day in days if day <= today_date}
    if not days:
        return (0, 0)

    first_day = min(days)
    last_day = today_date if today_date in days else today_date - timedelta(days=1)
    longest = 0
    current = 0
    frozen_months = set()

    day = first_day
    while day <= last_day:
        if day in days:
            current += 1
            longest = max(longest, current)
        else:
            month = (day.year, day.month)
            if month not in frozen_months:
                frozen_months.add(month)
            else:
                longest = max(longest, current)
                current = 0
        day += timedelta(days=1)

    return (longest, current)

# -------- Level 4 --------
# (longest, current) streak of weeks in a row that met the goal.
def weekly_streaks(checkins, resolution, per_week, today):
    today_date = date.fromisoformat(today)
    days = {
        date.fromisoformat(checkin_date)
        for checkin_date, checkin_res in checkins
        if checkin_res == resolution
        and date.fromisoformat(checkin_date) <= today_date
    }
    if not days:
        return (0, 0)

    weekly_days = {}
    for day in days:
        week_start = day - timedelta(days=day.weekday())
        weekly_days.setdefault(week_start, set()).add(day)

    first_week = min(weekly_days)
    current_week = today_date - timedelta(days=today_date.weekday())
    longest = 0
    current = 0

    week_start = first_week
    while week_start <= current_week:
        if len(weekly_days.get(week_start, set())) >= per_week:
            current += 1
            longest = max(longest, current)
        elif week_start != current_week:
            current = 0
        week_start += timedelta(days=7)

    return (longest, current)


# -------- Level 5 --------
# Turn the messy log into check ins. Returns (checkins, bad_lines).
def clean_log(lines, goals, today):
    today_date = date.fromisoformat(today)
    goal_names = {name.strip().lower() for name in goals}
    checkins = []
    bad_lines = []

    def parse_date(value):
        if (
            len(value) == 10
            and value[4] == "-"
            and value[7] == "-"
            and value.isascii()
            and value[:4].isdigit()
            and value[5:7].isdigit()
            and value[8:10].isdigit()
        ):
            try:
                return date.fromisoformat(value)
            except ValueError:
                return None

        if value.count("/") == 2:
            month, day, year = value.split("/")
            if (
                len(month) in (1, 2)
                and len(day) in (1, 2)
                and len(year) == 4
                and value.isascii()
                and month.isdigit()
                and day.isdigit()
                and year.isdigit()
            ):
                try:
                    return date(int(year), int(month), int(day))
                except ValueError:
                    return None

        return None

    for line_number, line in enumerate(lines, start=1):
        if not isinstance(line, str):
            bad_lines.append(line_number)
            continue

        parts = line.split(",")
        if len(parts) != 2:
            bad_lines.append(line_number)
            continue

        date_text, resolution = (part.strip().lower() for part in parts)
        if resolution not in goal_names:
            bad_lines.append(line_number)
            continue

        if date_text == "undo":
            for index in range(len(checkins) - 1, -1, -1):
                if checkins[index][1] == resolution:
                    del checkins[index]
                    break
            else:
                bad_lines.append(line_number)
            continue

        checkin_date = parse_date(date_text)
        if checkin_date is None or checkin_date > today_date:
            bad_lines.append(line_number)
            continue

        checkins.append((checkin_date.isoformat(), resolution))

    return (checkins, bad_lines)


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    rows = []

    for resolution, goal in goals.items():
        normalized_resolution = resolution.strip().lower()
        days = days_done(checkins, normalized_resolution)
        if isinstance(goal, str) and goal.strip().lower() == "daily":
            longest, current = freeze_streaks(
                checkins, normalized_resolution, today
            )
            unit = "days"
        elif isinstance(goal, int) and not isinstance(goal, bool):
            longest, current = weekly_streaks(
                checkins, normalized_resolution, goal, today
            )
            unit = "weeks"
        else:
            raise ValueError(f"Unsupported goal for {resolution!r}: {goal!r}")

        rows.append((normalized_resolution, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
