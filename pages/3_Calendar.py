"""
GoWild Flight Finder - Blackout Calendar Page

Visual calendar of restricted GoWild travel dates.
"""

import streamlit as st
from datetime import date, timedelta
import calendar

from utils.gowild import (
    get_blackout_ranges,
    is_blackout_date,
    get_all_blackout_dates,
)

st.set_page_config(
    page_title="Blackout Calendar - GoWild Flight Finder",
    page_icon="✈️",
    layout="wide",
)

# Custom CSS for calendar
st.markdown("""
<style>
    .calendar-container {
        font-family: 'Arial', sans-serif;
    }
    .calendar-month {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    .calendar-header {
        text-align: center;
        font-size: 1.2rem;
        font-weight: bold;
        color: #333;
        margin-bottom: 0.5rem;
    }
    .calendar-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 2px;
    }
    .calendar-day-header {
        text-align: center;
        font-weight: bold;
        padding: 5px;
        background-color: #00874C;
        color: white;
        font-size: 0.8rem;
    }
    .calendar-day {
        text-align: center;
        padding: 8px 4px;
        border: 1px solid #e0e0e0;
        background-color: white;
        font-size: 0.85rem;
    }
    .calendar-day-empty {
        background-color: #f8f9fa;
        border: 1px solid #e0e0e0;
    }
    .calendar-day-blackout {
        background-color: #dc3545 !important;
        color: white !important;
        font-weight: bold;
    }
    .calendar-day-today {
        border: 2px solid #00874C;
        font-weight: bold;
    }
    .blackout-legend {
        display: inline-block;
        width: 20px;
        height: 20px;
        background-color: #dc3545;
        margin-right: 8px;
        vertical-align: middle;
        border-radius: 3px;
    }
    .available-legend {
        display: inline-block;
        width: 20px;
        height: 20px;
        background-color: white;
        border: 1px solid #e0e0e0;
        margin-right: 8px;
        vertical-align: middle;
        border-radius: 3px;
    }
    .blackout-card {
        background-color: #fff;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 5px 5px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .blackout-title {
        font-weight: bold;
        color: #dc3545;
    }
    .blackout-dates {
        color: #666;
        font-size: 0.9rem;
    }
    .stat-card {
        background: linear-gradient(135deg, #dc3545 0%, #b02a37 100%);
        border-radius: 10px;
        padding: 1.5rem;
        color: white;
        text-align: center;
    }
    .stat-number {
        font-size: 2.5rem;
        font-weight: bold;
    }
    .stat-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
</style>
""", unsafe_allow_html=True)


def generate_month_calendar_html(year: int, month: int, blackout_dates: list[date]) -> str:
    """Generate HTML for a single month calendar."""
    cal = calendar.Calendar(firstweekday=6)  # Start with Sunday
    month_name = calendar.month_name[month]

    html = f'<div class="calendar-month">'
    html += f'<div class="calendar-header">{month_name} {year}</div>'
    html += '<div class="calendar-grid">'

    # Day headers
    for day in ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]:
        html += f'<div class="calendar-day-header">{day}</div>'

    # Day cells
    today = date.today()
    for week in cal.monthdayscalendar(year, month):
        for day in week:
            if day == 0:
                html += '<div class="calendar-day calendar-day-empty"></div>'
            else:
                current_date = date(year, month, day)
                classes = ["calendar-day"]

                if current_date in blackout_dates:
                    classes.append("calendar-day-blackout")
                if current_date == today:
                    classes.append("calendar-day-today")

                class_str = " ".join(classes)
                html += f'<div class="{class_str}">{day}</div>'

    html += '</div></div>'
    return html


def main():
    st.title("📅 GoWild Blackout Calendar")
    st.markdown("View dates when the GoWild pass is **not available** for travel")

    # Get blackout info
    blackout_ranges = get_blackout_ranges()
    all_blackout_dates = get_all_blackout_dates()

    # Stats
    total_blackout_days = len(all_blackout_dates)
    total_periods = len(blackout_ranges)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{total_blackout_days}</div>
            <div class="stat-label">Total Blackout Days in 2025</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{total_periods}</div>
            <div class="stat-label">Blackout Periods</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        days_in_year = 365
        available_days = days_in_year - total_blackout_days
        st.markdown(f"""
        <div class="stat-card" style="background: linear-gradient(135deg, #00874C 0%, #005C33 100%);">
            <div class="stat-number">{available_days}</div>
            <div class="stat-label">Available Travel Days</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Legend
    st.markdown("""
    <div style="margin-bottom: 1rem;">
        <span class="blackout-legend"></span> Blackout Date (GoWild Not Available)
        &nbsp;&nbsp;&nbsp;
        <span class="available-legend"></span> Available for GoWild Travel
    </div>
    """, unsafe_allow_html=True)

    # Calendar year selector
    year = st.selectbox("Select Year", [2025], index=0)

    # Display calendars
    st.subheader(f"📆 {year} Calendar View")

    # Display months in 3 columns
    for row in range(4):  # 4 rows
        cols = st.columns(3)
        for col_idx, col in enumerate(cols):
            month = row * 3 + col_idx + 1
            if month <= 12:
                with col:
                    calendar_html = generate_month_calendar_html(year, month, all_blackout_dates)
                    st.markdown(calendar_html, unsafe_allow_html=True)

    st.markdown("---")

    # Blackout period details
    st.subheader("🚫 2025 Blackout Periods")

    for start, end, description in blackout_ranges:
        duration = (end - start).days + 1

        st.markdown(f"""
        <div class="blackout-card">
            <div class="blackout-title">{description}</div>
            <div class="blackout-dates">
                {start.strftime('%B %d')} - {end.strftime('%B %d, %Y')} ({duration} days)
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Check specific date
    st.subheader("🔍 Check a Specific Date")

    check_date = st.date_input(
        "Select a date to check",
        value=date.today(),
        min_value=date(2025, 1, 1),
        max_value=date(2025, 12, 31),
    )

    if is_blackout_date(check_date):
        st.error(f"""
        ### ⛔ {check_date.strftime('%B %d, %Y')} is a BLACKOUT DATE

        The GoWild pass cannot be used for travel on this date.

        **Reason:** This date falls within a peak travel period.
        """)

        # Find nearest available dates
        nearest_before = check_date
        nearest_after = check_date

        for i in range(1, 30):
            before = check_date - timedelta(days=i)
            after = check_date + timedelta(days=i)

            if not is_blackout_date(before) and nearest_before == check_date:
                nearest_before = before
            if not is_blackout_date(after) and nearest_after == check_date:
                nearest_after = after

            if nearest_before != check_date and nearest_after != check_date:
                break

        st.info(f"""
        **Nearest Available Dates:**
        - Before: {nearest_before.strftime('%B %d, %Y')} ({(check_date - nearest_before).days} days earlier)
        - After: {nearest_after.strftime('%B %d, %Y')} ({(nearest_after - check_date).days} days later)
        """)

    else:
        st.success(f"""
        ### ✅ {check_date.strftime('%B %d, %Y')} is AVAILABLE

        You can use your GoWild pass for travel on this date!

        Remember: Booking opens at **12:01 AM Mountain Time** the day before for domestic flights.
        """)

    # Tips
    st.markdown("---")
    st.info("""
    **💡 Blackout Date Tips:**

    - Blackout dates coincide with major holidays and peak travel periods
    - Plan alternative dates around blackout periods for better availability
    - Some blackout periods have gaps (like Thanksgiving) - look for those windows!
    - International destinations follow the same blackout calendar
    - These dates are set by Frontier and may change - always verify on their website
    """)

    # Export option
    st.markdown("---")
    st.subheader("📥 Export Blackout Dates")

    export_text = "2025 GoWild Blackout Dates\n" + "=" * 30 + "\n\n"
    for start, end, desc in blackout_ranges:
        export_text += f"{desc}:\n  {start.strftime('%B %d')} - {end.strftime('%B %d, %Y')}\n\n"

    st.download_button(
        label="Download Blackout Dates (TXT)",
        data=export_text,
        file_name="gowild_blackout_dates_2025.txt",
        mime="text/plain",
    )


if __name__ == "__main__":
    main()
