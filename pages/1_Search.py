"""
GoWild Flight Finder - Search Page

Main flight discovery interface with filters and flight cards.
"""

import streamlit as st
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

from utils.api import get_flights_for_date, get_available_destinations
from utils.gowild import (
    DENVER_TZ,
    is_blackout_date,
    get_booking_status,
    calculate_gowild_cost,
    get_cost_estimate_range,
    format_cost,
    get_frontier_booking_url,
    get_all_blackout_dates,
)
from utils.data import DEN_FRONTIER_ROUTES

st.set_page_config(
    page_title="Search Flights - GoWild Flight Finder",
    page_icon="✈️",
    layout="wide",
)

# Custom CSS for flight cards
st.markdown("""
<style>
    .flight-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 0.75rem 0;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .flight-card:hover {
        border-color: #00874C;
        box-shadow: 0 4px 8px rgba(0,135,76,0.15);
    }
    .flight-number {
        font-size: 1.3rem;
        font-weight: bold;
        color: #00874C;
    }
    .destination-name {
        font-size: 1.1rem;
        font-weight: 600;
        color: #333;
    }
    .flight-time {
        font-size: 1.5rem;
        font-weight: bold;
    }
    .flight-duration {
        color: #666;
        font-size: 0.85rem;
    }
    .status-open {
        background-color: #28a745;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .status-pending {
        background-color: #ffc107;
        color: #333;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .status-blackout {
        background-color: #dc3545;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .cost-estimate {
        color: #00874C;
        font-weight: bold;
        font-size: 1.2rem;
    }
    .international-badge {
        background-color: #17a2b8;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-size: 0.75rem;
        margin-left: 0.5rem;
    }
    .blackout-warning {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "saved_searches" not in st.session_state:
        st.session_state.saved_searches = []
    if "selected_date" not in st.session_state:
        st.session_state.selected_date = date.today() + timedelta(days=1)


def render_sidebar_filters():
    """Render sidebar filter controls."""
    st.sidebar.header("🔍 Flight Filters")

    # Date picker with blackout highlighting
    st.sidebar.subheader("📅 Travel Date")

    # Get blackout dates for reference
    blackout_dates = get_all_blackout_dates()

    min_date = date.today()
    max_date = date.today() + timedelta(days=90)

    selected_date = st.sidebar.date_input(
        "Select Date",
        value=st.session_state.selected_date,
        min_value=min_date,
        max_value=max_date,
        help="Dates highlighted in red are blackout dates",
    )

    # Check if selected date is blackout
    if is_blackout_date(selected_date):
        st.sidebar.markdown("""
        <div class="blackout-warning">
            ⚠️ <strong>Blackout Date!</strong><br>
            GoWild not available on this date.
        </div>
        """, unsafe_allow_html=True)

    st.sidebar.markdown("---")

    # Destination dropdown
    st.sidebar.subheader("🎯 Destination")

    destinations = get_available_destinations(include_international=True)
    dest_options = ["All Destinations"] + [f"{d['name']}" for d in destinations]
    dest_codes = [None] + [d["code"] for d in destinations]

    selected_dest_idx = st.sidebar.selectbox(
        "Select Destination",
        range(len(dest_options)),
        format_func=lambda x: dest_options[x],
    )
    selected_dest = dest_codes[selected_dest_idx]

    st.sidebar.markdown("---")

    # Time of day filter
    st.sidebar.subheader("🕐 Time of Day")

    time_options = {
        "All": "All Times",
        "Morning": "Morning (5am-12pm)",
        "Afternoon": "Afternoon (12pm-6pm)",
        "Evening": "Evening (6pm-11pm)",
        "Red-eye": "Red-eye (11pm-5am)",
    }

    selected_time = st.sidebar.radio(
        "Departure Time",
        options=list(time_options.keys()),
        format_func=lambda x: time_options[x],
    )

    st.sidebar.markdown("---")

    # Day of week (for multi-day search)
    st.sidebar.subheader("📆 Day Preferences")

    day_options = ["Any Day", "Weekdays Only", "Weekends Only"]
    selected_day_pref = st.sidebar.radio("Day Preference", day_options)

    st.sidebar.markdown("---")

    # International toggle
    st.sidebar.subheader("🌎 Route Type")
    show_international = st.sidebar.checkbox("Include International Routes", value=True)

    return {
        "date": selected_date,
        "destination": selected_dest,
        "time_of_day": selected_time,
        "day_preference": selected_day_pref,
        "include_international": show_international,
    }


def render_flight_card(flight: dict, flight_date: date):
    """Render a single flight card."""
    is_intl = flight.get("is_international", False)

    # Get booking status
    status, time_until, status_text = get_booking_status(flight_date, is_intl)

    # Get cost estimate
    min_cost, max_cost = get_cost_estimate_range(is_intl)

    # Status badge
    if status == "open":
        status_class = "status-open"
    elif status == "blackout":
        status_class = "status-blackout"
    else:
        status_class = "status-pending"

    # International badge
    intl_badge = '<span class="international-badge">INTL</span>' if is_intl else ""

    with st.container():
        col1, col2, col3, col4 = st.columns([2, 2, 1.5, 1.5])

        with col1:
            st.markdown(f"""
            <div>
                <span class="flight-number">{flight['flight_number']}</span>
                {intl_badge}
            </div>
            <div class="destination-name">{flight.get('destination_name', flight['destination'])}</div>
            """, unsafe_allow_html=True)

        with col2:
            dep_time = flight.get('departure_time', 'N/A')
            arr_time = flight.get('arrival_time', 'N/A')
            duration = flight.get('duration_display', '')

            st.markdown(f"""
            <div class="flight-time">{dep_time} → {arr_time}</div>
            <div class="flight-duration">{duration} • Nonstop</div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="cost-estimate">{format_cost(min_cost)} - {format_cost(max_cost)}</div>
            <div style="font-size: 0.8rem; color: #666;">Est. taxes & fees</div>
            """, unsafe_allow_html=True)

        with col4:
            st.markdown(f'<span class="{status_class}">{status_text}</span>', unsafe_allow_html=True)

            # Booking link
            booking_url = get_frontier_booking_url("DEN", flight["destination"], flight_date)
            st.markdown(f"[Book on Frontier]({booking_url})")

        # Reminder button
        if status == "pending" and time_until:
            with st.expander("⏰ Set Reminder"):
                hours_until = int(time_until.total_seconds() // 3600)

                st.info(f"""
                **Booking opens in {hours_until} hours**

                To set a reminder:
                1. Set a phone alarm for **11:55 PM MT** the night before
                2. Have the Frontier app ready
                3. Refresh at exactly **12:01 AM MT**

                *GoWild seats are limited and go fast!*
                """)

                if st.button(f"💾 Save Search", key=f"save_{flight['flight_number']}_{flight_date}"):
                    st.session_state.saved_searches.append({
                        "flight": flight,
                        "date": flight_date,
                        "saved_at": datetime.now(DENVER_TZ),
                    })
                    st.success("Search saved!")

        st.markdown("---")


def render_calendar_view(flights: list, selected_date: date, filters: dict):
    """Render a calendar view of flight availability."""
    st.subheader("📅 7-Day Overview")

    cols = st.columns(7)

    for i, col in enumerate(cols):
        check_date = selected_date + timedelta(days=i)
        day_name = check_date.strftime("%a")
        day_num = check_date.strftime("%d")

        with col:
            if is_blackout_date(check_date):
                st.markdown(f"""
                <div style="text-align: center; padding: 10px; background-color: #f8d7da; border-radius: 5px;">
                    <strong>{day_name}</strong><br>
                    <span style="font-size: 1.5rem; color: #721c24;">{day_num}</span><br>
                    <span style="font-size: 0.7rem; color: #721c24;">BLACKOUT</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Get flight count for this day
                day_flights, _, _ = get_flights_for_date(
                    check_date,
                    filters["destination"],
                    filters["include_international"],
                    filters["time_of_day"],
                )
                flight_count = len(day_flights)

                if check_date == selected_date:
                    bg_color = "#d4edda"
                    border = "2px solid #00874C"
                else:
                    bg_color = "#f8f9fa"
                    border = "1px solid #dee2e6"

                st.markdown(f"""
                <div style="text-align: center; padding: 10px; background-color: {bg_color}; border-radius: 5px; border: {border};">
                    <strong>{day_name}</strong><br>
                    <span style="font-size: 1.5rem;">{day_num}</span><br>
                    <span style="font-size: 0.75rem; color: #00874C;">{flight_count} flights</span>
                </div>
                """, unsafe_allow_html=True)


def main():
    init_session_state()

    st.title("🔍 Search Flights")
    st.markdown("Find Frontier flights from Denver (DEN)")

    # Sidebar filters
    filters = render_sidebar_filters()

    # Check for blackout
    if is_blackout_date(filters["date"]):
        st.error("""
        ### ⛔ Blackout Date Selected

        The GoWild pass is **not available** for travel on this date.

        Please select a different date to search for flights.
        """)

        # Show nearby available dates
        st.subheader("Next Available Dates")
        check_date = filters["date"]
        available_dates = []

        for i in range(1, 15):
            next_date = check_date + timedelta(days=i)
            if not is_blackout_date(next_date):
                available_dates.append(next_date)
                if len(available_dates) >= 3:
                    break

        for avail_date in available_dates:
            st.write(f"✅ {avail_date.strftime('%A, %B %d, %Y')}")

        return

    # Current time for status
    now = datetime.now(DENVER_TZ)
    st.caption(f"Current Denver Time: {now.strftime('%I:%M %p MT')}")

    # View toggle and refresh controls
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        view_mode = st.radio(
            "View Mode",
            ["List View", "Calendar View"],
            horizontal=True,
        )

    with col3:
        force_refresh = st.button("🔄 Refresh Data", use_container_width=True)

    # Fetch flights
    with st.spinner("Loading flights..."):
        flights, last_updated, data_source = get_flights_for_date(
            filters["date"],
            filters["destination"],
            filters["include_international"],
            filters["time_of_day"],
            force_refresh=force_refresh,
        )

    # Data source and last updated info
    if last_updated:
        update_str = last_updated.strftime("%I:%M %p MT")
        source_color = "#28a745" if data_source in ["AeroDataBox", "Amadeus"] else "#6c757d"
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
            <span style="color: {source_color}; font-size: 0.85rem;">
                📡 Data source: <strong>{data_source}</strong>
            </span>
            <span style="color: #666; font-size: 0.85rem;">
                Last updated: <strong>{update_str}</strong>
            </span>
        </div>
        """, unsafe_allow_html=True)

    # Results header
    st.markdown("---")

    if view_mode == "Calendar View":
        render_calendar_view(flights, filters["date"], filters)
        st.markdown("---")

    # Flight results
    st.subheader(f"✈️ {len(flights)} Flights on {filters['date'].strftime('%A, %B %d, %Y')}")

    if not flights:
        st.info("No flights found matching your criteria. Try adjusting your filters.")
    else:
        # Sort options
        sort_option = st.selectbox(
            "Sort by",
            ["Departure Time", "Destination", "Cost (Low to High)"],
        )

        if sort_option == "Departure Time":
            flights.sort(key=lambda x: x.get("departure_time", ""))
        elif sort_option == "Destination":
            flights.sort(key=lambda x: x.get("destination_name", x.get("destination", "")))
        elif sort_option == "Cost (Low to High)":
            flights.sort(key=lambda x: 0 if not x.get("is_international") else 1)

        # Render flight cards
        for flight in flights:
            render_flight_card(flight, filters["date"])

    # Saved searches
    if st.session_state.saved_searches:
        st.markdown("---")
        st.subheader("💾 Saved Searches")

        for i, saved in enumerate(st.session_state.saved_searches):
            with st.expander(f"{saved['flight']['flight_number']} to {saved['flight']['destination']} - {saved['date']}"):
                st.write(f"Saved: {saved['saved_at'].strftime('%Y-%m-%d %H:%M')}")
                if st.button("Remove", key=f"remove_{i}"):
                    st.session_state.saved_searches.pop(i)
                    st.rerun()

    # Disclaimer
    st.markdown("---")
    st.caption("""
    **Disclaimer:** This app shows schedule information only. GoWild seat availability is
    capacity-controlled and varies. Always verify availability on flyfrontier.com before booking.
    """)


if __name__ == "__main__":
    main()
