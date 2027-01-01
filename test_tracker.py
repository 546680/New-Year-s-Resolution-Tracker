from tracker import clean_log, daily_streaks, days_done, freeze_streaks, weekly_streaks


def test_out_of_order_dates_are_sorted():
    checkins = [
        ("2027-04-03", "read"),
        ("2027-04-01", "read"),
        ("2027-04-02", "read"),
    ]
    assert daily_streaks(checkins, "read", "2027-04-03") == (3, 3)


def test_duplicate_same_day_checkins_count_once():
    checkins = [
        ("2027-04-01", "read"),
        ("2027-04-01", "read"),
        ("2027-04-02", "read"),
    ]
    assert days_done(checkins, "read") == 2
    assert daily_streaks(checkins, "read", "2027-04-02") == (2, 2)


def test_unchecked_today_does_not_break_daily_streak():
    checkins = [("2027-04-08", "read"), ("2027-04-09", "read")]
    assert daily_streaks(checkins, "read", "2027-04-10") == (2, 2)


def test_unchecked_today_does_not_use_monthly_freeze():
    checkins = [("2027-04-08", "read"), ("2027-04-09", "read")]
    assert freeze_streaks(checkins, "read", "2027-04-10") == (2, 2)


def test_monthly_freeze_is_available_again_next_month():
    checkins = [
        ("2027-12-29", "read"),
        ("2027-12-31", "read"),
        ("2028-01-02", "read"),
    ]
    assert freeze_streaks(checkins, "read", "2028-01-02") == (3, 3)


def test_incomplete_current_week_does_not_break_weekly_streak():
    checkins = [
        ("2027-02-22", "gym"),
        ("2027-02-23", "gym"),
        ("2027-03-01", "gym"),
        ("2027-03-02", "gym"),
        ("2027-03-08", "gym"),
    ]
    assert weekly_streaks(checkins, "gym", 2, "2027-03-10") == (2, 2)


def test_undo_uses_add_order_not_date_order():
    lines = [
        "2027-04-20, read",
        "2027-04-03, read",
        "undo, read",
    ]
    checkins, bad_lines = clean_log(lines, {"read": "daily"}, "2027-04-30")
    assert checkins == [("2027-04-20", "read")]
    assert bad_lines == []


def run_tests():
    tests = [
        (
            test_out_of_order_dates_are_sorted,
            "Out-of-order entries still produce chronological streaks.",
        ),
        (
            test_duplicate_same_day_checkins_count_once,
            "Repeated check-ins on one date do not inflate streaks or day counts.",
        ),
        (
            test_unchecked_today_does_not_break_daily_streak,
            "Today is unfinished, so a streak through yesterday remains current.",
        ),
        (
            test_unchecked_today_does_not_use_monthly_freeze,
            "An unchecked today is not treated as a missed day or freeze.",
        ),
        (
            test_monthly_freeze_is_available_again_next_month,
            "A new calendar month gets its own first-miss freeze.",
        ),
        (
            test_incomplete_current_week_does_not_break_weekly_streak,
            "An unfinished current week does not break a weekly streak.",
        ),
        (
            test_undo_uses_add_order_not_date_order,
            "Undo removes the latest-added check-in even when its date is earlier.",
        ),
    ]
    for test, reason in tests:
        test()
        print(f"PASS: {reason}")
    print("All tracker edge-case tests passed.")


if __name__ == "__main__":
    run_tests()
