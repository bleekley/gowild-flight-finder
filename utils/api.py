"""
Flight data API integration for AeroDataBox (via RapidAPI) with Amadeus fallback.
Includes caching and fallback to static data.
"""

import streamlit as st
import requests
from datetime import datetime, date, time, timedelta
from typing import List, Dict, Optional, Any, Tuple
from zoneinfo import ZoneInfo
import random

from utils.data import DEN_FRONTIER_ROUTES, get_route_display_name, format_duration


DENVER_TZ = ZoneInfo("America/Denver")

# Frontier Airlines codes
FRONTIER_IATA = "F9"
FRONTIER_ICAO = "FFT"

# Track last update times
_last_update_times: Dict[str, datetime] = {}


def get_api_key() -> Optional[str]:
    """Get the RapidAPI key from Streamlit secrets."""
    try:
        key = st.secrets.get("RAPIDAPI_KEY")
        if key and "your" not in key.lower():
            return key
        return None
    except Exception:
        return None


def get_amadeus_credentials() -> Tuple[Optional[str], Optional[str]]:
    """Get Amadeus API credentials from Streamlit secrets."""
    try:
        client_id = st.secrets.get("AMADEUS_CLIENT_ID") or st.secrets.get("AMADEUS_API_KEY")
        client_secret = st.secrets.get("AMADEUS_CLIENT_SECRET") or st.secrets.get("AMADEUS_API_SECRET")
        if client_id and client_secret and "your" not in client_id.lower():
            return client_id, client_secret
        return None, None
    except Exception:
        return None, None


@st.cache_data(ttl=3600)
def _get_amadeus_token() -> Optional[str]:
    """Get Amadeus OAuth token."""
    client_id, client_secret = get_amadeus_credentials()
    if not client_id or not client_secret:
        return None

    try:
        response = requests.post(
            "https://api.amadeus.com/v1/security/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            timeout=10,
        )
        response.raise_for_status()
        return response.json().get("access_token")
    except Exception:
        return None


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

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            st.warning("API rate limit reached. Using cached/fallback data.")
        return None
    except Exception:
        return None


@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_flight_schedule_aerodatabox(
    origin: str = "DEN",
    destination: Optional[str] = None,
    flight_date: Optional[date] = None,
) -> Tuple[Optional[List[Dict]], Optional[datetime]]:
    """
    Fetch flight schedule from AeroDataBox API.
    Returns (flights, last_updated) tuple.
    """
    api_key = get_api_key()
    if not api_key or not flight_date:
        return None, None

    # Format date for API - use ICAO code KDEN and time range
    date_str = flight_date.strftime("%Y-%m-%d")
    url = f"https://aerodatabox.p.rapidapi.com/flights/airports/icao/KDEN/{date_str}T00:00/{date_str}T23:59"

    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com",
    }

    params = {
        "direction": "Departure",
        "withCancelled": "false",
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        last_updated = datetime.now(DENVER_TZ)

        # Filter for Frontier flights
        frontier_flights = []
        for flight in data.get("departures", []):
            airline = flight.get("airline", {})
            if airline.get("iata") == FRONTIER_IATA or airline.get("icao") == FRONTIER_ICAO:
                dest = flight.get("arrival", {}).get("airport", {}).get("iata")
                if destination is None or dest == destination:
                    # Parse departure time
                    dep_time_str = flight.get("departure", {}).get("scheduledTime", {}).get("local", "")
                    arr_time_str = flight.get("arrival", {}).get("scheduledTime", {}).get("local", "")

                    # Extract just the time portion (HH:MM)
                    dep_time = dep_time_str[11:16] if len(dep_time_str) > 16 else dep_time_str
                    arr_time = arr_time_str[11:16] if len(arr_time_str) > 16 else arr_time_str

                    frontier_flights.append({
                        "flight_number": flight.get("number"),
                        "destination": dest,
                        "departure_time": dep_time,
                        "arrival_time": arr_time,
                        "status": flight.get("status"),
                        "aircraft": flight.get("aircraft", {}).get("model"),
                    })

        return (frontier_flights if frontier_flights else None, last_updated)

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            st.warning("AeroDataBox rate limit reached. Trying Amadeus...")
        return None, None
    except Exception:
        return None, None


@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_flight_schedule_amadeus(
    destination: str,
    flight_date: date,
) -> Tuple[Optional[List[Dict]], Optional[datetime]]:
    """
    Fetch flight schedule from Amadeus API as fallback.
    Returns (flights, last_updated) tuple.
    """
    token = _get_amadeus_token()
    if not token:
        return None, None

    try:
        headers = {"Authorization": f"Bearer {token}"}
        params = {
            "originLocationCode": "DEN",
            "destinationLocationCode": destination,
            "departureDate": flight_date.strftime("%Y-%m-%d"),
            "adults": 1,
            "includedAirlineCodes": "F9",
            "nonStop": "true",
            "max": 10,
        }

        response = requests.get(
            "https://api.amadeus.com/v2/shopping/flight-offers",
            headers=headers,
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        last_updated = datetime.now(DENVER_TZ)

        flights = []
        for offer in data.get("data", []):
            for itinerary in offer.get("itineraries", []):
                for segment in itinerary.get("segments", []):
                    if segment.get("carrierCode") == "F9":
                        dep_time = segment.get("departure", {}).get("at", "")[11:16]
                        arr_time = segment.get("arrival", {}).get("at", "")[11:16]

                        flights.append({
                            "flight_number": f"F9{segment.get('number', '')}",
                            "destination": segment.get("arrival", {}).get("iataCode"),
                            "departure_time": dep_time,
                            "arrival_time": arr_time,
                            "status": "Scheduled",
                            "aircraft": segment.get("aircraft", {}).get("code"),
                        })

        return (flights if flights else None, last_updated)

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            st.warning("Amadeus rate limit reached. Using fallback data.")
        return None, None
    except Exception:
        return None, None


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
    force_refresh: bool = False,
) -> Tuple[List[Dict], Optional[datetime], str]:
    """
    Get flight schedule for a specific date.
    Tries AeroDataBox first, then Amadeus, then falls back to simulated data.

    Returns: (flights, last_updated, data_source)
    """
    last_updated = None
    data_source = "simulated"

    # Clear cache if force refresh
    if force_refresh:
        fetch_flight_schedule_aerodatabox.clear()
        if destination:
            fetch_flight_schedule_amadeus.clear()

    # Try AeroDataBox first
    api_flights, last_updated = fetch_flight_schedule_aerodatabox("DEN", destination, flight_date)

    if api_flights:
        data_source = "AeroDataBox"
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
        # Try Amadeus as fallback (only for specific destination)
        if destination:
            amadeus_flights, last_updated = fetch_flight_schedule_amadeus(destination, flight_date)
            if amadeus_flights:
                data_source = "Amadeus"
                for flight in amadeus_flights:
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
                flights = amadeus_flights
            else:
                # Fall back to simulated data
                flights = generate_simulated_flights(flight_date, destination, include_international)
                last_updated = datetime.now(DENVER_TZ)
        else:
            # Fall back to simulated data
            flights = generate_simulated_flights(flight_date, destination, include_international)
            last_updated = datetime.now(DENVER_TZ)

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

    return flights, last_updated, data_source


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
    client_id, client_secret = get_amadeus_credentials()
    if client_id and client_secret:
        status["amadeus"]["configured"] = True
        # Try to get token
        token = _get_amadeus_token()
        if token:
            status["amadeus"]["working"] = True
            if not status["aerodatabox"]["working"]:
                status["using_fallback"] = False

    return status
