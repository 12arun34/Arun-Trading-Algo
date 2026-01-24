# Maximum allowed period (in days) for each interval
INTERVAL_PERIOD_LIMITS = {
    "1m": 7,
    "2m": 60,
    "5m": 60,
    "15m": 60,
    "30m": 60,
    "60m": 730,
    "1h": 730,
    "90m": 60,
    "1d": None,     # No practical limit
    "5d": None,
    "1wk": None,
    "1mo": None,
    "3mo": None,
}


def validate_interval_period(interval: str, period_days: str) -> bool:
    if interval not in INTERVAL_PERIOD_LIMITS:
        print(f"Invalid interval: {interval}")
        return False
    if not period_days.strip().isdigit() or int(period_days.strip()) <= 0:
        print(f"Invalid period: {period_days}")
        return False

    max_days = INTERVAL_PERIOD_LIMITS[interval]
    requested_days = int(period_days.strip())

    if max_days is None :
        return True

    if requested_days > max_days:
        print(
            f"Invalid combination: interval='{interval}' "
            f"supports maximum period of {max_days} days, "
            f"but '{period_days}' was requested"
        )
        return False
    return True
