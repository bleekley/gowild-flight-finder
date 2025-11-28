"""
GoWild Flight Finder - Guide Page

Comprehensive guide to GoWild booking rules, tips, and fee breakdown.
"""

import streamlit as st

from utils.gowild import (
    calculate_gowild_cost,
    format_cost,
    get_cost_estimate_range,
)

st.set_page_config(
    page_title="GoWild Guide - GoWild Flight Finder",
    page_icon="✈️",
    layout="wide",
)

# Custom CSS
st.markdown("""
<style>
    .guide-section {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .tip-box {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 5px 5px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 5px 5px 0;
    }
    .important-box {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 5px 5px 0;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 5px 5px 0;
    }
    .fee-table {
        width: 100%;
        border-collapse: collapse;
    }
    .fee-table th, .fee-table td {
        padding: 10px;
        text-align: left;
        border-bottom: 1px solid #ddd;
    }
    .fee-table th {
        background-color: #00874C;
        color: white;
    }
    .fee-table tr:hover {
        background-color: #f5f5f5;
    }
    .timeline {
        border-left: 3px solid #00874C;
        padding-left: 20px;
        margin: 20px 0;
    }
    .timeline-item {
        position: relative;
        padding-bottom: 20px;
    }
    .timeline-dot {
        position: absolute;
        left: -31px;
        width: 15px;
        height: 15px;
        background-color: #00874C;
        border-radius: 50%;
    }
    .timeline-time {
        font-weight: bold;
        color: #00874C;
    }
</style>
""", unsafe_allow_html=True)


def render_booking_rules():
    """Render the booking rules section."""
    st.header("📋 Booking Rules")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🇺🇸 Domestic Flights")

        st.markdown("""
        <div class="guide-section">
            <h4>Booking Window Opens:</h4>
            <p style="font-size: 1.5rem; color: #00874C; font-weight: bold;">
                12:01 AM Mountain Time<br>
                Day Before Departure
            </p>

            <h4>Example:</h4>
            <p>For a flight on <strong>Saturday, March 15</strong>:</p>
            <ul>
                <li>Booking opens: <strong>Friday, March 14 at 12:01 AM MT</strong></li>
                <li>You have until the flight departs to book</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.subheader("🌎 International Flights")

        st.markdown("""
        <div class="guide-section">
            <h4>Booking Window Opens:</h4>
            <p style="font-size: 1.5rem; color: #17a2b8; font-weight: bold;">
                12:01 AM Mountain Time<br>
                10 Days Before Departure
            </p>

            <h4>Example:</h4>
            <p>For a flight to Cancun on <strong>Saturday, March 15</strong>:</p>
            <ul>
                <li>Booking opens: <strong>Wednesday, March 5 at 12:01 AM MT</strong></li>
                <li>More time to plan international trips!</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="important-box">
        <strong>⚠️ Critical Information:</strong><br>
        <ul>
            <li>Time is based on <strong>departure city local time</strong> (Denver = Mountain Time)</li>
            <li>GoWild seats are <strong>capacity-controlled</strong> - not every flight has availability</li>
            <li>Seats can sell out within minutes of the booking window opening</li>
            <li>You can only book <strong>one-way</strong> flights with GoWild</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


def render_cost_calculator():
    """Render the interactive cost calculator."""
    st.header("💰 Cost Calculator")

    st.markdown("""
    GoWild flights are **not free**! You still pay taxes and fees on each segment.
    Use this calculator to estimate your costs.
    """)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Flight Options")

        is_international = st.checkbox("International Flight", value=False)
        include_carryon = st.checkbox("Add Carry-On Bag", value=False)

        seat_option = st.selectbox(
            "Seat Selection",
            ["No Selection", "Standard Seat", "Stretch Seat", "Upfront Seat"],
        )

        seat_map = {
            "No Selection": None,
            "Standard Seat": "standard",
            "Stretch Seat": "stretch",
            "Upfront Seat": "upfront",
        }

    with col2:
        st.subheader("Cost Breakdown")

        costs = calculate_gowild_cost(
            is_international=is_international,
            include_carryon=include_carryon,
            seat_selection=seat_map[seat_option],
        )

        # Display as table
        st.markdown("""
        <table class="fee-table">
            <tr>
                <th>Fee Type</th>
                <th>Amount</th>
            </tr>
        """, unsafe_allow_html=True)

        fee_descriptions = {
            "base_fare": "Base Fare (GoWild)",
            "tsa_fee": "TSA Security Fee",
            "passenger_facility_charge": "Passenger Facility Charge (PFC)",
            "september_11_fee": "September 11 Security Fee",
            "segment_fee": "Segment Fee",
            "international_taxes": "International Taxes & Fees",
            "customs_fee": "U.S. Customs Fee",
            "immigration_fee": "Immigration Fee",
            "aphis_fee": "APHIS Fee",
            "carryon_bag": "Carry-On Bag",
            "seat_selection": "Seat Selection",
        }

        rows = ""
        for key, value in costs.items():
            if key != "total":
                desc = fee_descriptions.get(key, key.replace("_", " ").title())
                rows += f"<tr><td>{desc}</td><td>{format_cost(value)}</td></tr>"

        rows += f'<tr style="font-weight: bold; background-color: #e9ecef;"><td>TOTAL</td><td style="color: #00874C; font-size: 1.2rem;">{format_cost(costs["total"])}</td></tr>'

        st.markdown(rows + "</table>", unsafe_allow_html=True)

    # Typical ranges
    st.markdown("---")
    st.subheader("📊 Typical Cost Ranges")

    col1, col2 = st.columns(2)

    with col1:
        min_dom, max_dom = get_cost_estimate_range(False)
        st.metric(
            "Domestic Flight",
            f"{format_cost(min_dom)} - {format_cost(max_dom)}",
            "Taxes & fees only",
        )

    with col2:
        min_intl, max_intl = get_cost_estimate_range(True)
        st.metric(
            "International Flight",
            f"{format_cost(min_intl)} - {format_cost(max_intl)}",
            "Taxes & fees only",
        )

    st.markdown("""
    <div class="tip-box">
        <strong>💡 Money-Saving Tips:</strong>
        <ul>
            <li>Skip seat selection - you'll be assigned a seat at check-in</li>
            <li>Pack light with just a personal item (free!)</li>
            <li>Carry-on bags cost $55-65 if you need more space</li>
            <li>Checked bags are additional ($35-65)</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


def render_booking_tips():
    """Render booking tips and strategies."""
    st.header("🎯 Booking Tips & Strategies")

    st.subheader("The 11:55 PM Strategy")

    st.markdown("""
    <div class="timeline">
        <div class="timeline-item">
            <div class="timeline-dot"></div>
            <div class="timeline-time">11:45 PM MT</div>
            <p>Open the Frontier app and website, log into your GoWild account</p>
        </div>
        <div class="timeline-item">
            <div class="timeline-dot"></div>
            <div class="timeline-time">11:55 PM MT</div>
            <p>Navigate to the flight search, enter your route and date</p>
        </div>
        <div class="timeline-item">
            <div class="timeline-dot"></div>
            <div class="timeline-time">11:59 PM MT</div>
            <p>Start refreshing the page every few seconds</p>
        </div>
        <div class="timeline-item">
            <div class="timeline-dot"></div>
            <div class="timeline-time">12:01 AM MT</div>
            <p>GoWild fares appear! Select and book immediately</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="success-box">
            <strong>✅ DO:</strong>
            <ul>
                <li>Have multiple devices ready (phone + computer)</li>
                <li>Save your payment info in advance</li>
                <li>Check multiple flight times - some have better availability</li>
                <li>Consider less popular routes for better odds</li>
                <li>Be flexible with dates and destinations</li>
                <li>Book early morning or late night flights (less competition)</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="important-box">
            <strong>❌ DON'T:</strong>
            <ul>
                <li>Assume every flight has GoWild seats</li>
                <li>Wait until the last minute to check</li>
                <li>Try to book round trips (not supported)</li>
                <li>Expect availability on blackout dates</li>
                <li>Forget about time zone differences</li>
                <li>Give up if first choice is gone - try alternatives!</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("🏆 Best Bets for Availability")

    st.markdown("""
    Based on route frequency and typical demand:

    | Route Type | Availability | Best Strategy |
    |------------|-------------|---------------|
    | **High-frequency routes** (LAS, PHX, LAX) | Moderate | More flights = more chances |
    | **Red-eye flights** | Good | Less popular times = better odds |
    | **Midweek travel** (Tue-Wed) | Good | Lower demand than weekends |
    | **Off-peak seasons** | Excellent | Avoid holidays and school breaks |
    | **Smaller markets** | Variable | Fewer flights but less competition |
    """)


def render_faq():
    """Render frequently asked questions."""
    st.header("❓ Frequently Asked Questions")

    faqs = [
        {
            "q": "Can I book round-trip flights with GoWild?",
            "a": "No. GoWild only allows one-way bookings. You'll need to book your outbound and return flights separately, each within their own booking windows."
        },
        {
            "q": "What happens if my flight is cancelled?",
            "a": "If Frontier cancels your flight, you'll receive a refund of the taxes and fees you paid. You can then try to book an alternative flight through GoWild."
        },
        {
            "q": "Can I change or cancel my GoWild booking?",
            "a": "Changes are not allowed on GoWild bookings. Cancellations may be possible but typically only refund the taxes/fees, not any add-ons purchased."
        },
        {
            "q": "Why can't I see GoWild fares on some flights?",
            "a": "GoWild seats are capacity-controlled. If no GoWild fares appear, either the booking window hasn't opened yet, or all GoWild seats have been claimed."
        },
        {
            "q": "Do I earn miles on GoWild flights?",
            "a": "Yes! You earn Frontier miles on GoWild flights just like regular bookings. Elite status qualification may vary - check Frontier's terms."
        },
        {
            "q": "Can I use GoWild for same-day travel?",
            "a": "Yes, as long as you book after 12:01 AM on the day before departure. Flights remain bookable until departure."
        },
        {
            "q": "What's included with a GoWild ticket?",
            "a": "Your ticket includes: the flight, one personal item (18x14x8 inches), and basic seat assignment at check-in. Everything else costs extra."
        },
        {
            "q": "Can I select seats in advance with GoWild?",
            "a": "Yes, but you'll pay the standard seat selection fee ($15-45 depending on seat type). Otherwise, you're assigned a seat at check-in."
        },
    ]

    for faq in faqs:
        with st.expander(faq["q"]):
            st.write(faq["a"])


def render_pass_comparison():
    """Render GoWild pass types comparison."""
    st.header("📦 GoWild Pass Types")

    st.markdown("""
    | Feature | GoWild All-You-Can-Fly | GoWild All-You-Can-Fly + |
    |---------|------------------------|--------------------------|
    | **Domestic Flights** | ✅ Unlimited | ✅ Unlimited |
    | **International Flights** | ❌ Not included | ✅ Included |
    | **Booking Window (Domestic)** | 1 day before | 1 day before |
    | **Booking Window (International)** | N/A | 10 days before |
    | **Annual Price** | ~$599-$999 | ~$1,999+ |
    | **Best For** | Domestic travelers | Frequent Mexico/Caribbean |
    """)

    st.markdown("""
    <div class="warning-box">
        <strong>⚠️ Note:</strong> Pass prices and terms may vary. Always check the current
        offerings on <a href="https://www.flyfrontier.com/gowild" target="_blank">flyfrontier.com/gowild</a>
        for the most up-to-date information.
    </div>
    """, unsafe_allow_html=True)


def main():
    st.title("📖 GoWild Guide")
    st.markdown("Everything you need to know about the Frontier GoWild All-You-Can-Fly Pass")

    # Navigation tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Booking Rules",
        "💰 Cost Calculator",
        "🎯 Tips & Strategies",
        "❓ FAQ",
        "📦 Pass Types",
    ])

    with tab1:
        render_booking_rules()

    with tab2:
        render_cost_calculator()

    with tab3:
        render_booking_tips()

    with tab4:
        render_faq()

    with tab5:
        render_pass_comparison()

    # Footer disclaimer
    st.markdown("---")
    st.caption("""
    **Disclaimer:** This guide is for informational purposes only. GoWild terms, pricing,
    and availability are subject to change by Frontier Airlines. Always refer to the official
    Frontier website for current program details and policies.
    """)


if __name__ == "__main__":
    main()
