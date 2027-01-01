from datetime import date, timedelta

from data import CHECKINS, GOALS, TODAY
from tracker import days_done, freeze_streaks, weekly_streaks


def analyze_resolution(checkins, resolution, goal, today):
    """Summarize one resolution and suggest a sustainable weekly target."""
    normalized_resolution = resolution.strip().lower()
    today_date = date.fromisoformat(today)
    history = [
        (checkin_date, checkin_resolution.strip().lower())
        for checkin_date, checkin_resolution in checkins
        if checkin_resolution.strip().lower() == normalized_resolution
        and date.fromisoformat(checkin_date) <= today_date
    ]
    days = days_done(history, normalized_resolution)
    unique_days = {
        date.fromisoformat(checkin_date)
        for checkin_date, _ in history
    }

    if unique_days:
        first_day = min(unique_days)
        first_week = first_day - timedelta(days=first_day.weekday())
        current_week = today_date - timedelta(days=today_date.weekday())
        weeks_observed = (current_week - first_week).days // 7 + 1
        average = days / weeks_observed
    else:
        weeks_observed = 0
        average = 0.0

    if isinstance(goal, str) and goal.strip().lower() == "daily":
        longest, current = freeze_streaks(history, normalized_resolution, today)
        streak_unit = "days"
    elif isinstance(goal, int) and not isinstance(goal, bool):
        longest, current = weekly_streaks(
            history, normalized_resolution, goal, today
        )
        streak_unit = "weeks"
    else:
        raise ValueError(f"Unsupported goal for {resolution!r}: {goal!r}")

    suggested_days = max(1, min(7, int(average + 0.5)))
    return {
        "days": days,
        "weeks_observed": weeks_observed,
        "average": average,
        "longest": longest,
        "current": current,
        "streak_unit": streak_unit,
        "suggested_days": suggested_days,
    }


def coach(checkins=CHECKINS, goals=GOALS, today=TODAY):
    """Print measured activity and a data-based weekly goal for each resolution."""
    for resolution, goal in goals.items():
        result = analyze_resolution(checkins, resolution, goal, today)
        suggested_days = result["suggested_days"]
        day_label = "day" if suggested_days == 1 else "days"

        print(f"{resolution}:")
        print(f"  Days done: {result['days']}")
        print(
            f"  Average: {result['average']:.1f} days per week "
            f"over {result['weeks_observed']} calendar weeks"
        )
        print(
            f"  Streaks: longest {result['longest']} "
            f"{result['streak_unit']}, current {result['current']} "
            f"{result['streak_unit']}"
        )
        print(f"  Suggested goal: {suggested_days} {day_label} per week")

        if result["weeks_observed"] == 0:
            print(
                "  Reason: There are no check-ins yet, so start with a small "
                "one-day-per-week goal."
            )
        else:
            print(
                f"  Reason: This target rounds your {result['average']:.1f}-day "
                f"weekly average to a manageable whole number. Your current "
                f"streak is {result['current']} {result['streak_unit']} "
                f"(longest: {result['longest']} {result['streak_unit']})."
            )
        print()


if __name__ == "__main__":
    coach()
