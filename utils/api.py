"""
Flight data API integration for AeroDataBox (via RapidAPI).
Includes caching and fallback to static data.
"""

import streamlit as st
import requests
from datetime import datetime, date, time, timedelta
from typing import List, Dict, Optional, Any
from zoneinfo import ZoneInfo
import random

from utils.data import DEN_FRONTIER_ROUTES, get_route_display_name, format_duration


DENVER_TZ = ZoneInfo("America/Denver")

# Frontier Airlines codes
FRONTIER_IATA = "F9"
FRONTIER_ICAO = "FFT"


def get_api_key() -> Optional[str]:
    """Get the RapidAPI key from Streamlit secrets."""
    try:
        return st.secrets.get("RAPIDAPI_KEY")
    except Exception:
        return None


def get_amadeus_credentials() -> tuple[Optional[str], Optional[str]]:
    """Get Amadeus API credentials from Streamlit secrets."""
    try:
        return (
            st.secrets.get("AMADEUS_API_KEY"),
            st.secrets.get("AMADEUS_API_SECRET"),
        )
    except Exception:
        return None, None


@st.cache_data(ttl=3600)  # Cache for 1 hour
def fetch_frontier_routes_from_api(origin: str = "DEN") -> Optional[List[Dict]]:
    """
    Fetch Frontier routes from AeroDataBox API.
    Returns None if API unavailable or error occurs.
    """
    api_key = get_api_key()
    if not api_key:
        return None

    url = f"https://aerodatabox.p.rapidapi.com/airports/iata/{origin}/routes"

    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com",
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        # Filter for Frontier flights only
        frontier_routes = []
        for route in data.get("routes", []):
            for airline in route.get("airlines", []):
                if airline.get("iata") == FRONTIER_IATA or airline.get("icao") == FRONTIER_ICAO:
                    frontier_routes.append({
                        "destination_code": route.get("destination", {}).get("iata"),
                        "destination_name": route.get("destination", {}).get("name"),
                        "average_duration_minutes": route.get("averageDurationMin"),
                    })
                    break

        return frontier_routes if frontier_routes else None

    except Exception as e:
        st.warning(f"API unavailable: {e}")
        return None


@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_flight_schedule(
    origin: str = "DEN",
    destination: Optional[str] = None,
    flight_date: Optional[date] = None,
) -> Optional[List[Dict]]:
    """
    Fetch flight schedule from AeroDataBox API.
    Returns None if API unavailable.
    """
    api_key = get_api_key()
    if not api_key or not flight_date:
        return None

    # Format date for API
    date_str = flight_date.strftime("%Y-%m-%d")

    url = f"https://aerodatabox.p.rapidapi.com/flights/airports/iata/{origin}/{date_str}"

    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com",
    }

    params = {
        "direction": "Departure",
        "withCancelled": "false",
        "withCodeshared": "false",
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        # Filter for Frontier flights
        frontier_flights = []
        for flight in data.get("departures", []):
            airline = flight.get("airline", {})
            if airline.get("iata") == FRONTIER_IATA or airline.get("icao") == FRONTIER_ICAO:
                dest = flight.get("arrival", {}).get("airport", {}).get("iata")
                if destination is None or dest == destination:
                    frontier_flights.append({
                        "flight_number": flight.get("number"),
                        "destination": dest,
                        "departure_time": flight.get("departure", {}).get("scheduledTime", {}).get("local"),
                        "arrival_time": flight.get("arrival", {}).get("scheduledTime", {}).get("local"),
                        "status": flight.get("status"),
                        "aircraft": flight.get("aircraft", {}).get("model"),
                    })

        return frontier_flights if frontier_flights else None

    except Exception as e:
        st.warning(f"Flight schedule API unavailable: {e}")
        return None


def generate_simulated_flights(
    flight_date: date,
    destination: Optional[str] = None,
    include_international: bool = True,
) -> List[Dict]:
    """
    Generate simulated flight schedule based on static route data.
    Used as fallback when API is unavailable.
    """
    flights = []

    # Filter routes
    routes = DEN_FRONTIER_ROUTES.copy()
    if destination:
        routes = {k: v for k, v in routes.items() if k == destination}
    if not include_international:
        routes = {k: v for k, v in routes.items() if not v["is_international"]}

    # Day of week affects frequency
    day_of_week = flight_date.weekday()

    # Common departure times for Frontier from DEN
    base_departure_times = [
        time(6, 0), time(6, 30), time(7, 0), time(7, 45),
        time(8, 30), time(9, 15), time(10, 0), time(10, 45),
        time(11, 30), time(12, 15), time(13, 0), time(14, 0),
        time(15, 0), time(15, 45), time(16, 30), time(17, 15),
        time(18, 0), time(19, 0), time(20, 0), time(21, 15),
        time(22, 0),
    ]

    # Use consistent seed for the date so same date always shows same flights
    random.seed(flight_date.toordinal())

    flight_num_base = 1000

    for code, route_info in routes.items():
        # Determine number of flights based on frequency
        weekly_freq = route_info["typical_frequencies_per_week"]
        # More flights on weekends for leisure destinations
        if day_of_week >= 4:  # Friday-Sunday
            daily_flights = max(1, (weekly_freq + 3) // 7)
        else:
            daily_flights = max(1, weekly_freq // 7)

        # Generate flights for this route
        available_times = random.sample(
            base_departure_times,
            min(daily_flights, len(base_departure_times)),
        )
        available_times.sort()

        for i, dep_time in enumerate(available_times):
            duration = route_info["typical_duration_minutes"]
            # Add some variation (+/- 10 min)
            duration += random.randint(-10, 10)

            dep_datetime = datetime.combine(flight_date, dep_time)
            arr_datetime = dep_datetime + timedelta(minutes=duration)

            flight_num = f"F9{flight_num_base + random.randint(0, 999)}"

            flights.append({
                "flight_number": flight_num,
                "destination": code,
                "destination_name": get_route_display_name(code),
                "departure_time": dep_datetime.strftime("%H:%M"),
                "arrival_time": arr_datetime.strftime("%H:%M"),
                "duration_minutes": duration,
                "duration_display": format_duration(duration),
                "is_international": route_info["is_international"],
                "status": "Scheduled",
            })

            flight_num_base += 1

    # Reset random seed
    random.seed()

    # Sort by departure time
    flights.sort(key=lambda x: x["departure_time"])

    return flights


def get_flights_for_date(
    flight_date: date,
    destination: Optional[str] = None,
    include_international: bool = True,
    time_of_day: Optional[str] = None,
) -> List[Dict]:
    """
    Get flight schedule for a specific date.
    Tries API first, falls back to simulated data.
    """
    # Try API first
    api_flights = fetch_flight_schedule("DEN", destination, flight_date)

    if api_flights:
        # Enrich API data with route info
        for flight in api_flights:
            dest = flight["destination"]
            if dest in DEN_FRONTIER_ROUTES:
                route_info = DEN_FRONTIER_ROUTES[dest]
                flight["destination_name"] = get_route_display_name(dest)
                flight["is_international"] = route_info["is_international"]
                flight["duration_minutes"] = route_info["typical_duration_minutes"]
                flight["duration_display"] = format_duration(route_info["typical_duration_minutes"])
            else:
                flight["destination_name"] = dest
                flight["is_international"] = False
                flight["duration_minutes"] = 120
                flight["duration_display"] = "~2h"

        flights = api_flights
    else:
        # Fall back to simulated data
        flights = generate_simulated_flights(flight_date, destination, include_international)

    # Filter by time of day if specified
    if time_of_day:
        filtered = []
        for flight in flights:
            dep_time = flight["departure_time"]
            if isinstance(dep_time, str):
                hour = int(dep_time.split(":")[0])
            else:
                hour = dep_time.hour

            if time_of_day == "Morning" and 5 <= hour < 12:
                filtered.append(flight)
            elif time_of_day == "Afternoon" and 12 <= hour < 18:
                filtered.append(flight)
            elif time_of_day == "Evening" and 18 <= hour < 23:
                filtered.append(flight)
            elif time_of_day == "Red-eye" and (hour >= 23 or hour < 5):
                filtered.append(flight)
            elif time_of_day == "All":
                filtered.append(flight)

        flights = filtered

    # Filter international if needed
    if not include_international:
        flights = [f for f in flights if not f.get("is_international", False)]

    return flights


def get_available_destinations(include_international: bool = True) -> List[Dict]:
    """Get list of available destinations with display names."""
    destinations = []

    for code, info in DEN_FRONTIER_ROUTES.items():
        if not include_international and info["is_international"]:
            continue

        destinations.append({
            "code": code,
            "name": get_route_display_name(code),
            "city": info["city"],
            "state": info["state"],
            "country": info["country"],
            "is_international": info["is_international"],
            "weekly_flights": info["typical_frequencies_per_week"],
            "flight_time": format_duration(info["typical_duration_minutes"]),
        })

    # Sort by city name
    destinations.sort(key=lambda x: x["city"])

    return destinations


def check_api_status() -> Dict[str, Any]:
    """Check the status of configured APIs."""
    status = {
        "aerodatabox": {
            "configured": False,
            "working": False,
        },
        "amadeus": {
            "configured": False,
            "working": False,
        },
        "using_fallback": True,
    }

    # Check AeroDataBox
    api_key = get_api_key()
    if api_key:
        status["aerodatabox"]["configured"] = True
        # Try a simple API call
        try:
            url = "https://aerodatabox.p.rapidapi.com/airports/iata/DEN"
            headers = {
                "X-RapidAPI-Key": api_key,
                "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com",
            }
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code == 200:
                status["aerodatabox"]["working"] = True
                status["using_fallback"] = False
        except Exception:
            pass

    # Check Amadeus
    api_key, api_secret = get_amadeus_credentials()
    if api_key and api_secret:
        status["amadeus"]["configured"] = True
        # Would need to implement token auth check here

    return status
