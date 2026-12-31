from data import CHECKINS, GOALS, TODAY
from tracker import days_done, freeze_streaks, weekly_streaks


def plural(value, singular):
    return singular if value == 1 else f"{singular}s"


def friendly_report(checkins, goals, today):
    for resolution, goal in goals.items():
        resolution = resolution.strip().lower()
        total_days = days_done(checkins, resolution)

        if isinstance(goal, str) and goal.strip().lower() == "daily":
            longest, current = freeze_streaks(checkins, resolution, today)
            streak_unit = "day"
        elif isinstance(goal, int) and not isinstance(goal, bool):
            longest, current = weekly_streaks(
                checkins, resolution, goal, today
            )
            streak_unit = "week"
        else:
            raise ValueError(f"Unsupported goal for {resolution!r}: {goal!r}")

        print(
            f"{resolution}: You have checked in on "
            f"{total_days} {plural(total_days, 'day')}. "
            f"Your longest streak is {longest} "
            f"{plural(longest, streak_unit)}, and your current streak is "
            f"{current} {plural(current, streak_unit)}."
        )


if __name__ == "__main__":
    friendly_report(CHECKINS, GOALS, TODAY)
