import calendar
from datetime import date

from data import CHECKINS, GOALS, TODAY


def draw_month(resolution, year, month, checkins=CHECKINS, today=TODAY):
    """Print a Monday-first calendar with hits, misses, and a monthly freeze."""
    resolution = resolution.strip().lower()
    goal_names = {name.strip().lower() for name in GOALS}
    if resolution not in goal_names:
        raise ValueError(f"Unknown resolution: {resolution!r}")

    today_date = date.fromisoformat(today)
    month_weeks = calendar.Calendar(firstweekday=calendar.MONDAY).monthdayscalendar(
        year, month
    )
    checkin_days = {
        date.fromisoformat(checkin_date)
        for checkin_date, checkin_resolution in checkins
        if checkin_resolution.strip().lower() == resolution
        and date.fromisoformat(checkin_date) <= today_date
    }
    first_checkin = min(checkin_days) if checkin_days else None

    # Assign one freeze to the first missed day after tracking has begun.
    markers = {}
    freeze_used = False
    for day_number in range(1, calendar.monthrange(year, month)[1] + 1):
        day = date(year, month, day_number)
        if (
            day > today_date
            or first_checkin is None
            or day < first_checkin
            or (day == today_date and day not in checkin_days)
        ):
            continue
        if day in checkin_days:
            markers[day_number] = "H"
        elif not freeze_used:
            markers[day_number] = "F"
            freeze_used = True
        else:
            markers[day_number] = "M"

    print(f"{calendar.month_name[month]} {year} - {resolution}")
    print("Mo  Tu  We  Th  Fr  Sa  Su")
    for week in month_weeks:
        cells = []
        for day_number in week:
            if day_number == 0:
                cells.append("   ")
            else:
                marker = markers.get(day_number, " ")
                cells.append(f"{day_number:2}{marker}")
        print("  ".join(cells))

    print(
        "Legend: H = check-in, F = this month's first missed day (streak freeze), "
        "M = missed day; blank = before the first check-in, today not yet checked "
        "in, or a future date."
    )


if __name__ == "__main__":
    sample_resolution = next(iter(GOALS))
    sample_year, sample_month, _ = map(int, TODAY.split("-"))
    draw_month(sample_resolution, sample_year, sample_month)
