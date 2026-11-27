"""Format travel durations for LINE messages."""

from math import floor


def format_duration(minutes):
    """Convert minutes into readable hours and minutes."""

    if minutes is None:
        return "尚未估算"

    # Round to the nearest whole minute for display.
    total_minutes = floor(minutes + 0.5)

    hours, remaining_minutes = divmod(total_minutes, 60)

    if hours == 0:
        return f"{remaining_minutes} 分鐘"

    if remaining_minutes == 0:
        return f"{hours} 小時"

    return f"{hours} 小時 {remaining_minutes} 分鐘"