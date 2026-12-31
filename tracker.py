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
    return None


# One row per resolution: (resolution, days, longest, current, unit).
def report(lines, goals, today):
    return None


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
