import json
from pathlib import Path
from tempfile import TemporaryDirectory

from data import CHECKINS


def save_checkins(checkins, filename="checkins.json"):
    """Write check-ins as a JSON list of date/resolution pairs."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(checkins, file, indent=2)


def load_checkins(filename="checkins.json"):
    """Load saved check-ins, or return the sample data if no file exists."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return list(CHECKINS)

    if not isinstance(data, list) or any(
        not isinstance(item, list)
        or len(item) != 2
        or not all(isinstance(value, str) for value in item)
        for item in data
    ):
        raise ValueError(
            f"{filename} must contain a JSON list of [date, resolution] pairs"
        )

    return [tuple(item) for item in data]


if __name__ == "__main__":
    # Use a temporary file so this example never overwrites real saved data.
    with TemporaryDirectory() as directory:
        sample_file = Path(directory) / "checkins.json"
        assert load_checkins(sample_file) == CHECKINS
        save_checkins(CHECKINS, sample_file)
        assert load_checkins(sample_file) == CHECKINS
        print("Storage test passed.")
