"""
GoWild booking rules, blackout dates, and cost calculator.
"""

from datetime import date, datetime, time, timedelta
from typing import List, Tuple, Optional
from zoneinfo import ZoneInfo

# Denver timezone
DENVER_TZ = ZoneInfo("America/Denver")

# 2025 Blackout Dates - GoWild pass not available
BLACKOUT_DATES_2025 = [
    # January 2-5
    (date(2025, 1, 2), date(2025, 1, 5)),
    # February 14-17 (Presidents Day Weekend / Valentine's)
    (date(2025, 2, 14), date(2025, 2, 17)),
    # March 7-16 (Spring Break)
    (date(2025, 3, 7), date(2025, 3, 16)),
    # April 17-21 (Easter)
    (date(2025, 4, 17), date(2025, 4, 21)),
    # May 23-26 (Memorial Day)
    (date(2025, 5, 23), date(2025, 5, 26)),
    # July 3-7 (Independence Day)
    (date(2025, 7, 3), date(2025, 7, 7)),
    # August 29 - September 1 (Labor Day)
    (date(2025, 8, 29), date(2025, 9, 1)),
    # November 25-26 (Thanksgiving week part 1)
    (date(2025, 11, 25), date(2025, 11, 26)),
    # November 29-30 (Thanksgiving week part 2)
    (date(2025, 11, 29), date(2025, 11, 30)),
    # December 20-23 (Christmas week part 1)
    (date(2025, 12, 20), date(2025, 12, 23)),
    # December 26-31 (Christmas week part 2 / New Year's)
    (date(2025, 12, 26), date(2025, 12, 31)),
]


def get_all_blackout_dates() -> List[date]:
    """Get a flat list of all blackout dates."""
    blackout_dates = []
    for start, end in BLACKOUT_DATES_2025:
        current = start
        while current <= end:
            blackout_dates.append(current)
            current += timedelta(days=1)
    return blackout_dates


def is_blackout_date(check_date: date) -> bool:
    """Check if a given date is a blackout date."""
    for start, end in BLACKOUT_DATES_2025:
        if start <= check_date <= end:
            return True
    return False


def get_blackout_ranges() -> List[Tuple[date, date, str]]:
    """Get blackout date ranges with descriptions."""
    return [
        (date(2025, 1, 2), date(2025, 1, 5), "New Year's"),
        (date(2025, 2, 14), date(2025, 2, 17), "Presidents Day / Valentine's"),
        (date(2025, 3, 7), date(2025, 3, 16), "Spring Break"),
        (date(2025, 4, 17), date(2025, 4, 21), "Easter"),
        (date(2025, 5, 23), date(2025, 5, 26), "Memorial Day"),
        (date(2025, 7, 3), date(2025, 7, 7), "Independence Day"),
        (date(2025, 8, 29), date(2025, 9, 1), "Labor Day"),
        (date(2025, 11, 25), date(2025, 11, 26), "Thanksgiving (Part 1)"),
        (date(2025, 11, 29), date(2025, 11, 30), "Thanksgiving (Part 2)"),
        (date(2025, 12, 20), date(2025, 12, 23), "Christmas (Part 1)"),
        (date(2025, 12, 26), date(2025, 12, 31), "Christmas / New Year's"),
    ]


def calculate_booking_window_open(
    flight_date: date, is_international: bool = False
) -> datetime:
    """
    Calculate when the GoWild booking window opens for a flight.

    Domestic: 12:01 AM local (Denver) time, day before departure
    International: 12:01 AM local (Denver) time, 10 days before departure
    """
    if is_international:
        days_before = 10
    else:
        days_before = 1

    booking_date = flight_date - timedelta(days=days_before)
    # 12:01 AM Denver time
    booking_time = datetime.combine(booking_date, time(0, 1))
    return booking_time.replace(tzinfo=DENVER_TZ)


def get_booking_status(
    flight_date: date, is_international: bool = False, current_time: Optional[datetime] = None
) -> Tuple[str, Optional[timedelta], str]:
    """
    Get the booking status for a flight.

    Returns:
        Tuple of (status, time_until_open, display_text)
        status: "open", "closed", "pending", "blackout"
        time_until_open: timedelta until booking opens (or None if open/closed)
        display_text: Human-readable status
    """
    if current_time is None:
        current_time = datetime.now(DENVER_TZ)
    elif current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=DENVER_TZ)

    # Check if blackout date
    if is_blackout_date(flight_date):
        return ("blackout", None, "BLACKOUT DATE - Not Available")

    # Check if flight date has passed
    today = current_time.date()
    if flight_date < today:
        return ("closed", None, "Flight Date Passed")

    # Calculate when booking opens
    booking_opens = calculate_booking_window_open(flight_date, is_international)

    # If booking window has opened
    if current_time >= booking_opens:
        # Check if it's still the booking window (typically same day for domestic)
        if flight_date == today:
            return ("open", None, "OPEN NOW - Book Today!")
        elif flight_date == today + timedelta(days=1):
            return ("open", None, "OPEN NOW")
        else:
            # For international, window is open but flight is more than 1 day away
            return ("open", None, "OPEN NOW")

    # Booking window not yet open
    time_until = booking_opens - current_time

    # Format the countdown
    total_seconds = int(time_until.total_seconds())
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    if days > 0:
        display = f"Opens in {days}d {hours}h {minutes}m"
    elif hours > 0:
        display = f"Opens in {hours}h {minutes}m"
    elif minutes > 0:
        display = f"Opens in {minutes}m {seconds}s"
    else:
        display = f"Opens in {seconds}s"

    return ("pending", time_until, display)


def calculate_gowild_cost(
    is_international: bool = False,
    include_carryon: bool = False,
    seat_selection: Optional[str] = None,
) -> dict:
    """
    Calculate the estimated GoWild flight cost (taxes and fees).

    Args:
        is_international: Whether the flight is international
        include_carryon: Whether to include carry-on bag fee
        seat_selection: None, "standard", "stretch", or "upfront"

    Returns:
        Dictionary with itemized costs and total
    """
    costs = {
        "base_fare": 0.01,
        "tsa_fee": 5.60,
        "passenger_facility_charge": 4.50,
        "september_11_fee": 5.60,
        "segment_fee": 4.80,
    }

    if is_international:
        # International flights have additional taxes/fees
        costs["international_taxes"] = 45.00  # Approximate
        costs["customs_fee"] = 5.77
        costs["immigration_fee"] = 7.00
        costs["aphis_fee"] = 3.96

    # Optional add-ons
    if include_carryon:
        costs["carryon_bag"] = 59.00  # Approximate (varies)

    if seat_selection:
        seat_prices = {
            "standard": 15.00,
            "stretch": 35.00,
            "upfront": 45.00,
        }
        costs["seat_selection"] = seat_prices.get(seat_selection, 0)

    costs["total"] = sum(costs.values())

    return costs


def get_cost_estimate_range(is_international: bool = False) -> Tuple[float, float]:
    """
    Get the typical cost range for a GoWild flight.

    Returns:
        Tuple of (minimum, maximum) estimated cost
    """
    if is_international:
        return (65.00, 120.00)
    else:
        return (15.00, 25.00)


def format_cost(amount: float) -> str:
    """Format a cost amount as currency."""
    return f"${amount:.2f}"


def get_next_midnight_denver() -> datetime:
    """Get the next midnight (12:01 AM) in Denver time."""
    now = datetime.now(DENVER_TZ)
    tomorrow = now.date() + timedelta(days=1)
    midnight = datetime.combine(tomorrow, time(0, 1))
    return midnight.replace(tzinfo=DENVER_TZ)


def time_until_next_midnight() -> timedelta:
    """Get the time remaining until the next midnight booking window."""
    now = datetime.now(DENVER_TZ)
    next_midnight = get_next_midnight_denver()
    return next_midnight - now


def format_countdown(td: timedelta) -> str:
    """Format a timedelta as a countdown string."""
    total_seconds = int(td.total_seconds())
    if total_seconds < 0:
        return "Now!"

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def get_time_of_day(departure_time: time) -> str:
    """
    Categorize a departure time into time of day.

    Morning: 5am-12pm
    Afternoon: 12pm-6pm
    Evening: 6pm-11pm
    Red-eye: 11pm-5am
    """
    hour = departure_time.hour

    if 5 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 18:
        return "Afternoon"
    elif 18 <= hour < 23:
        return "Evening"
    else:
        return "Red-eye"


def get_frontier_booking_url(
    origin: str = "DEN",
    destination: str = "",
    date: Optional[date] = None,
) -> str:
    """Generate a Frontier Airlines booking URL."""
    base_url = "https://www.flyfrontier.com/booking/results/"

    if destination and date:
        date_str = date.strftime("%Y-%m-%d")
        return f"{base_url}?origin={origin}&destination={destination}&date={date_str}&type=ow&adult=1"

    return "https://www.flyfrontier.com/"
