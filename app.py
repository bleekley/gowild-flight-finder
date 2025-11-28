"""
GoWild Flight Finder - Main Application

A Streamlit app to help Frontier Airlines GoWild All-You-Can-Fly Pass holders
discover direct flights from Denver (DEN) and time their bookings.
"""

import streamlit as st
from datetime import datetime
from zoneinfo import ZoneInfo

from utils.gowild import time_until_next_midnight, format_countdown, DENVER_TZ
from utils.api import check_api_status

# Page configuration
st.set_page_config(
    page_title="GoWild Flight Finder",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #00874C;
        text-align: center;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-top: 0;
        margin-bottom: 2rem;
    }
    .countdown-box {
        background: linear-gradient(135deg, #00874C 0%, #005C33 100%);
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
        color: white;
        margin: 1rem 0;
    }
    .countdown-time {
        font-size: 2.5rem;
        font-weight: bold;
        font-family: monospace;
    }
    .countdown-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .disclaimer {
        background-color: #FFF3CD;
        border-left: 4px solid #FFC107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 5px 5px 0;
    }
    .info-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        border: 1px solid #dee2e6;
    }
    .stat-number {
        font-size: 2rem;
        font-weight: bold;
        color: #00874C;
    }
    .stat-label {
        color: #666;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)


def main():
    # Header
    st.markdown('<p class="main-header">✈️ GoWild Flight Finder</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Discover Frontier flights from Denver • Time your bookings</p>',
        unsafe_allow_html=True,
    )

    # Current time display
    now = datetime.now(DENVER_TZ)
    st.markdown(f"**Current Denver Time:** {now.strftime('%I:%M %p MT • %A, %B %d, %Y')}")

    # Countdown to next booking window
    st.markdown("---")

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        time_until = time_until_next_midnight()
        countdown_str = format_countdown(time_until)

        st.markdown(f"""
        <div class="countdown-box">
            <div class="countdown-label">Next Booking Window Opens In</div>
            <div class="countdown-time">{countdown_str}</div>
            <div class="countdown-label">12:01 AM Mountain Time</div>
        </div>
        """, unsafe_allow_html=True)

        # Auto-refresh button
        if st.button("🔄 Refresh Countdown", use_container_width=True):
            st.rerun()

    st.markdown("---")

    # Quick stats
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="info-card">
            <div class="stat-number">35+</div>
            <div class="stat-label">Direct Destinations</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <div class="stat-number">~$20</div>
            <div class="stat-label">Domestic (taxes/fees)</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="info-card">
            <div class="stat-number">24hrs</div>
            <div class="stat-label">Domestic Booking Window</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="info-card">
            <div class="stat-number">10 days</div>
            <div class="stat-label">International Booking</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Quick navigation
    st.subheader("Quick Navigation")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.page_link("pages/1_Search.py", label="🔍 Search Flights", icon="✈️")
        st.caption("Find available flights by date and destination")

    with col2:
        st.page_link("pages/2_Routes.py", label="🗺️ Browse Routes", icon="🗺️")
        st.caption("Explore all DEN Frontier destinations")

    with col3:
        st.page_link("pages/3_Calendar.py", label="📅 Blackout Calendar", icon="📅")
        st.caption("View restricted travel dates")

    with col4:
        st.page_link("pages/4_Guide.py", label="📖 GoWild Guide", icon="📖")
        st.caption("Learn booking rules and tips")

    st.markdown("---")

    # Disclaimer
    st.markdown("""
    <div class="disclaimer">
        <strong>⚠️ Important Disclaimer</strong><br>
        This app shows <strong>schedule information only</strong>. GoWild seat availability is
        capacity-controlled and cannot be checked via any API. You must verify actual availability
        on <a href="https://www.flyfrontier.com" target="_blank">flyfrontier.com</a>.
        Availability is not guaranteed.
    </div>
    """, unsafe_allow_html=True)

    # API Status (in expander)
    with st.expander("🔧 System Status"):
        status = check_api_status()

        if status["using_fallback"]:
            st.info("📊 Using simulated flight data (API not configured)")
        else:
            st.success("✅ Live API data available")

        col1, col2 = st.columns(2)
        with col1:
            if status["aerodatabox"]["configured"]:
                if status["aerodatabox"]["working"]:
                    st.success("AeroDataBox API: Connected")
                else:
                    st.warning("AeroDataBox API: Configured but not responding")
            else:
                st.info("AeroDataBox API: Not configured")

        with col2:
            if status["amadeus"]["configured"]:
                st.info("Amadeus API: Configured")
            else:
                st.info("Amadeus API: Not configured")


if __name__ == "__main__":
    main()
