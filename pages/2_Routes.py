"""
GoWild Flight Finder - Routes Page

Browse all DEN Frontier destinations with flight frequencies.
"""

import streamlit as st
import pandas as pd

from utils.api import get_available_destinations
from utils.data import DEN_FRONTIER_ROUTES, format_duration
from utils.gowild import get_cost_estimate_range, format_cost

st.set_page_config(
    page_title="Routes - GoWild Flight Finder",
    page_icon="✈️",
    layout="wide",
)

# Custom CSS
st.markdown("""
<style>
    .route-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        border: 1px solid #e0e0e0;
        transition: all 0.2s ease;
    }
    .route-card:hover {
        border-color: #00874C;
        box-shadow: 0 4px 8px rgba(0,135,76,0.15);
    }
    .route-city {
        font-size: 1.3rem;
        font-weight: bold;
        color: #333;
    }
    .route-code {
        font-size: 1rem;
        color: #00874C;
        font-weight: bold;
    }
    .route-info {
        color: #666;
        font-size: 0.9rem;
    }
    .domestic-section {
        border-left: 4px solid #00874C;
        padding-left: 1rem;
    }
    .international-section {
        border-left: 4px solid #17a2b8;
        padding-left: 1rem;
    }
    .stat-box {
        background: linear-gradient(135deg, #00874C 0%, #005C33 100%);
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


def render_route_card(route: dict):
    """Render a single route card."""
    min_cost, max_cost = get_cost_estimate_range(route["is_international"])

    col1, col2, col3, col4 = st.columns([2, 1.5, 1.5, 1])

    with col1:
        intl_badge = "🌎" if route["is_international"] else "🇺🇸"
        st.markdown(f"""
        <div>
            <span class="route-city">{intl_badge} {route['city']}</span>
        </div>
        <div class="route-code">{route['code']} • {route['state']}, {route['country']}</div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="route-info">
            <strong>Flight Time:</strong> {route['flight_time']}<br>
            <strong>Weekly Flights:</strong> ~{route['weekly_flights']}
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="route-info">
            <strong>Est. Cost:</strong><br>
            {format_cost(min_cost)} - {format_cost(max_cost)}
        </div>
        """, unsafe_allow_html=True)

    with col4:
        if st.button("Search", key=f"search_{route['code']}", use_container_width=True):
            st.switch_page("pages/1_Search.py")


def main():
    st.title("🗺️ DEN Frontier Routes")
    st.markdown("Explore all direct Frontier destinations from Denver International Airport")

    # Get all routes
    destinations = get_available_destinations(include_international=True)

    # Stats
    domestic_count = sum(1 for d in destinations if not d["is_international"])
    intl_count = sum(1 for d in destinations if d["is_international"])
    total_weekly = sum(d["weekly_flights"] for d in destinations)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-number">{len(destinations)}</div>
            <div class="stat-label">Total Destinations</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-number">{domestic_count}</div>
            <div class="stat-label">Domestic Routes</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-number">{intl_count}</div>
            <div class="stat-label">International Routes</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="stat-box">
            <div class="stat-number">{total_weekly}+</div>
            <div class="stat-label">Weekly Departures</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Filter and view options
    col1, col2 = st.columns([2, 1])

    with col1:
        search_query = st.text_input("🔍 Search destinations", placeholder="City name or airport code...")

    with col2:
        view_mode = st.selectbox("View", ["Cards", "Table"])

    # Route type filter
    route_filter = st.radio(
        "Filter by Route Type",
        ["All Routes", "Domestic Only", "International Only"],
        horizontal=True,
    )

    # Filter destinations
    filtered = destinations.copy()

    if search_query:
        search_lower = search_query.lower()
        filtered = [
            d for d in filtered
            if search_lower in d["city"].lower()
            or search_lower in d["code"].lower()
            or search_lower in d["state"].lower()
        ]

    if route_filter == "Domestic Only":
        filtered = [d for d in filtered if not d["is_international"]]
    elif route_filter == "International Only":
        filtered = [d for d in filtered if d["is_international"]]

    st.markdown("---")

    if view_mode == "Table":
        # Table view
        df_data = []
        for d in filtered:
            min_cost, max_cost = get_cost_estimate_range(d["is_international"])
            df_data.append({
                "Code": d["code"],
                "City": d["city"],
                "State/Region": d["state"],
                "Country": d["country"],
                "Type": "International" if d["is_international"] else "Domestic",
                "Flight Time": d["flight_time"],
                "Weekly Flights": d["weekly_flights"],
                "Est. Cost": f"{format_cost(min_cost)} - {format_cost(max_cost)}",
            })

        df = pd.DataFrame(df_data)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Code": st.column_config.TextColumn("Code", width="small"),
                "Weekly Flights": st.column_config.NumberColumn("Weekly Flights", width="small"),
            },
        )

    else:
        # Card view
        # Separate domestic and international
        domestic = [d for d in filtered if not d["is_international"]]
        international = [d for d in filtered if d["is_international"]]

        if domestic:
            st.markdown('<div class="domestic-section">', unsafe_allow_html=True)
            st.subheader(f"🇺🇸 Domestic Destinations ({len(domestic)})")
            st.markdown('</div>', unsafe_allow_html=True)

            for route in domestic:
                with st.container():
                    render_route_card(route)
                    st.markdown("---")

        if international:
            st.markdown('<div class="international-section">', unsafe_allow_html=True)
            st.subheader(f"🌎 International Destinations ({len(international)})")
            st.markdown("*10-day advance booking window*")
            st.markdown('</div>', unsafe_allow_html=True)

            for route in international:
                with st.container():
                    render_route_card(route)
                    st.markdown("---")

    # Map visualization (text representation since we don't have geopy)
    st.markdown("---")
    st.subheader("📍 Route Map Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**West Coast & Mountain**")
        west_routes = ["LAX", "SFO", "SEA", "PDX", "SAN", "LAS", "PHX", "SLC"]
        for code in west_routes:
            if code in DEN_FRONTIER_ROUTES:
                route = DEN_FRONTIER_ROUTES[code]
                st.write(f"• {route['city']} ({code}) - {format_duration(route['typical_duration_minutes'])}")

    with col2:
        st.markdown("**East Coast & Midwest**")
        east_routes = ["LGA", "EWR", "BOS", "PHL", "BWI", "ORD", "MDW", "DTW", "MSP"]
        for code in east_routes:
            if code in DEN_FRONTIER_ROUTES:
                route = DEN_FRONTIER_ROUTES[code]
                st.write(f"• {route['city']} ({code}) - {format_duration(route['typical_duration_minutes'])}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**South & Southeast**")
        south_routes = ["ATL", "MIA", "FLL", "MCO", "TPA", "CLT", "RDU", "BNA"]
        for code in south_routes:
            if code in DEN_FRONTIER_ROUTES:
                route = DEN_FRONTIER_ROUTES[code]
                st.write(f"• {route['city']} ({code}) - {format_duration(route['typical_duration_minutes'])}")

    with col2:
        st.markdown("**Texas & Mexico**")
        texas_routes = ["DFW", "AUS", "HOU", "IAH", "CUN", "SJD", "PVR", "GDL", "MTY"]
        for code in texas_routes:
            if code in DEN_FRONTIER_ROUTES:
                route = DEN_FRONTIER_ROUTES[code]
                flag = "🇲🇽" if route["country"] == "Mexico" else ""
                st.write(f"• {flag} {route['city']} ({code}) - {format_duration(route['typical_duration_minutes'])}")

    # Tips
    st.markdown("---")
    st.info("""
    **💡 Route Tips:**
    - Routes with higher weekly frequency have more GoWild options
    - LAS, PHX, and LAX typically have the most daily flights
    - International routes require 10-day advance booking
    - Weekend flights to leisure destinations fill faster
    """)


if __name__ == "__main__":
    main()
