from datetime import date

from data import CHECKINS, GOALS, TODAY
from tracker import freeze_streaks, weekly_streaks


def choose_resolution(goals):
    """Prompt until the user enters a resolution listed in GOALS."""
    valid_goals = {name.strip().lower() for name in goals}
    while True:
        resolution = input(
            f"Resolution ({', '.join(sorted(valid_goals))}): "
        ).strip().lower()
        if resolution in valid_goals:
            return resolution
        print("That resolution is not in GOALS. Please try again.")


def check_in(checkins, goals, today):
    """Add a valid check-in, using today when the date prompt is blank."""
    resolution = choose_resolution(goals)
    date_text = input(f"Date in YYYY-MM-DD format (blank for {today}): ").strip()
    if not date_text:
        date_text = today

    try:
        checkin_date = date.fromisoformat(date_text)
    except ValueError:
        print("Invalid date. Use YYYY-MM-DD.")
        return

    if checkin_date.isoformat() != date_text or date_text > today:
        print(f"Enter a valid date no later than {today}.")
        return

    checkins.append((date_text, resolution))
    print(f"Checked in for {resolution} on {date_text}.")


def undo_check_in(checkins, goals):
    """Remove the most recently added check-in for the chosen resolution."""
    resolution = choose_resolution(goals)
    for index in range(len(checkins) - 1, -1, -1):
        if checkins[index][1] == resolution:
            removed = checkins.pop(index)
            print(f"Removed the {resolution} check-in from {removed[0]}.")
            return
    print(f"There are no check-ins to undo for {resolution}.")


def show_streaks(checkins, goals, today):
    """Print longest and current streaks for every configured resolution."""
    for resolution, goal in goals.items():
        name = resolution.strip().lower()
        if isinstance(goal, str) and goal.strip().lower() == "daily":
            longest, current = freeze_streaks(checkins, name, today)
            unit = "days"
        elif isinstance(goal, int) and not isinstance(goal, bool):
            longest, current = weekly_streaks(checkins, name, goal, today)
            unit = "weeks"
        else:
            raise ValueError(f"Unsupported goal for {resolution!r}: {goal!r}")

        print(
            f"{name}: longest streak {longest} {unit}; "
            f"current streak {current} {unit}."
        )


def run_menu(checkins=CHECKINS, goals=GOALS, today=TODAY):
    """Run the interactive check-in menu until the user chooses to quit."""
    while True:
        print(
            "\nCheck-in menu\n"
            "1. Check in: choose a goal and date (blank uses TODAY).\n"
            "2. Undo: remove the latest-added check-in for a goal.\n"
            "3. View streaks: show longest and current streaks for all goals.\n"
            "4. Quit."
        )
        choice = input("Choose an option (1-4): ").strip()
        if choice == "1":
            check_in(checkins, goals, today)
        elif choice == "2":
            undo_check_in(checkins, goals)
        elif choice == "3":
            show_streaks(checkins, goals, today)
        elif choice == "4":
            print("Goodbye!")
            return
        else:
            print("Choose 1, 2, 3, or 4.")


if __name__ == "__main__":
    run_menu()
