from flask import Flask, abort, redirect, render_template, request, url_for

from data import CHECKINS, GOALS, TODAY
from tracker import days_done, freeze_streaks, weekly_streaks


app = Flask(__name__)
checkins = list(CHECKINS)
GOAL_NAMES = {name.strip().lower(): name for name in GOALS}


def build_resolution_rows():
    """Calculate each resolution's days done and longest/current streaks."""
    rows = []
    for resolution, goal in GOALS.items():
        normalized_resolution = resolution.strip().lower()
        days = days_done(checkins, normalized_resolution)

        if isinstance(goal, str) and goal.strip().lower() == "daily":
            longest, current = freeze_streaks(
                checkins, normalized_resolution, TODAY
            )
            unit = "days"
        elif isinstance(goal, int) and not isinstance(goal, bool):
            longest, current = weekly_streaks(
                checkins, normalized_resolution, goal, TODAY
            )
            unit = "weeks"
        else:
            raise ValueError(f"Unsupported goal for {resolution!r}: {goal!r}")

        rows.append(
            {
                "name": resolution,
                "days": days,
                "longest": longest,
                "current": current,
                "unit": unit,
            }
        )
    return rows


def requested_resolution():
    """Return a known normalized resolution or reject the submitted form."""
    submitted = request.form.get("resolution", "").strip().lower()
    if submitted not in GOAL_NAMES:
        abort(400, description="Choose a resolution from the list.")
    return submitted


@app.route("/", methods=["GET"])
def index():
    messages = {
        "checked-in": "Check-in saved.",
        "undone": "The most recently added check-in was undone.",
        "nothing-to-undo": "There is no check-in for that resolution to undo.",
    }
    return render_template(
        "index.html",
        resolutions=build_resolution_rows(),
        today=TODAY,
        message=messages.get(request.args.get("status")),
    )


@app.route("/check-in", methods=["POST"])
def check_in():
    resolution = requested_resolution()
    checkins.append((TODAY, resolution))
    return redirect(url_for("index", status="checked-in"))


@app.route("/undo", methods=["POST"])
def undo():
    resolution = requested_resolution()
    for index in range(len(checkins) - 1, -1, -1):
        if checkins[index][1] == resolution:
            checkins.pop(index)
            return redirect(url_for("index", status="undone"))
    return redirect(url_for("index", status="nothing-to-undo"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
