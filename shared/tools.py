from datetime import date, timedelta


def get_current_date() -> dict:
    """Get today's date, day of week, and the dates for the current week (Monday through Sunday).

    Call this tool whenever the user references relative dates like
    "this week", "this weekend", "next Saturday", "spring break", etc.
    Use the returned dates to build accurate search queries.

    Returns:
        A dict with today's date, day of week, and start/end dates for the current week.
    """
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)

    week_dates = []
    for i in range(7):
        d = monday + timedelta(days=i)
        week_dates.append({
            "date": d.isoformat(),
            "day_of_week": d.strftime("%A"),
            "is_today": d == today,
        })

    return {
        "today": today.isoformat(),
        "day_of_week": today.strftime("%A"),
        "week_start": monday.isoformat(),
        "week_end": sunday.isoformat(),
        "week_dates": week_dates,
    }
