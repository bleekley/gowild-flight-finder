"""
Static DEN route data fallback for Frontier Airlines.
Used when API is unavailable or for supplementary route information.
"""

from typing import Dict, List, TypedDict


class RouteInfo(TypedDict):
    code: str
    city: str
    state: str
    country: str
    is_international: bool
    typical_duration_minutes: int
    typical_frequencies_per_week: int


# Known Frontier routes from Denver (DEN)
DEN_FRONTIER_ROUTES: Dict[str, RouteInfo] = {
    # Domestic Routes
    "ATL": {
        "code": "ATL",
        "city": "Atlanta",
        "state": "GA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 195,
        "typical_frequencies_per_week": 14,
    },
    "AUS": {
        "code": "AUS",
        "city": "Austin",
        "state": "TX",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 150,
        "typical_frequencies_per_week": 21,
    },
    "BNA": {
        "code": "BNA",
        "city": "Nashville",
        "state": "TN",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 165,
        "typical_frequencies_per_week": 10,
    },
    "BOS": {
        "code": "BOS",
        "city": "Boston",
        "state": "MA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 240,
        "typical_frequencies_per_week": 7,
    },
    "BWI": {
        "code": "BWI",
        "city": "Baltimore",
        "state": "MD",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 210,
        "typical_frequencies_per_week": 7,
    },
    "CLE": {
        "code": "CLE",
        "city": "Cleveland",
        "state": "OH",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 175,
        "typical_frequencies_per_week": 7,
    },
    "CLT": {
        "code": "CLT",
        "city": "Charlotte",
        "state": "NC",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 195,
        "typical_frequencies_per_week": 7,
    },
    "DFW": {
        "code": "DFW",
        "city": "Dallas-Fort Worth",
        "state": "TX",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 135,
        "typical_frequencies_per_week": 21,
    },
    "DTW": {
        "code": "DTW",
        "city": "Detroit",
        "state": "MI",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 180,
        "typical_frequencies_per_week": 7,
    },
    "EWR": {
        "code": "EWR",
        "city": "Newark",
        "state": "NJ",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 230,
        "typical_frequencies_per_week": 7,
    },
    "FLL": {
        "code": "FLL",
        "city": "Fort Lauderdale",
        "state": "FL",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 225,
        "typical_frequencies_per_week": 14,
    },
    "HOU": {
        "code": "HOU",
        "city": "Houston (Hobby)",
        "state": "TX",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 165,
        "typical_frequencies_per_week": 14,
    },
    "IAH": {
        "code": "IAH",
        "city": "Houston (IAH)",
        "state": "TX",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 165,
        "typical_frequencies_per_week": 7,
    },
    "LAS": {
        "code": "LAS",
        "city": "Las Vegas",
        "state": "NV",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 120,
        "typical_frequencies_per_week": 35,
    },
    "LAX": {
        "code": "LAX",
        "city": "Los Angeles",
        "state": "CA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 150,
        "typical_frequencies_per_week": 21,
    },
    "LGA": {
        "code": "LGA",
        "city": "New York (LaGuardia)",
        "state": "NY",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 225,
        "typical_frequencies_per_week": 7,
    },
    "MCI": {
        "code": "MCI",
        "city": "Kansas City",
        "state": "MO",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 90,
        "typical_frequencies_per_week": 14,
    },
    "MCO": {
        "code": "MCO",
        "city": "Orlando",
        "state": "FL",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 210,
        "typical_frequencies_per_week": 21,
    },
    "MDW": {
        "code": "MDW",
        "city": "Chicago (Midway)",
        "state": "IL",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 150,
        "typical_frequencies_per_week": 14,
    },
    "MIA": {
        "code": "MIA",
        "city": "Miami",
        "state": "FL",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 225,
        "typical_frequencies_per_week": 14,
    },
    "MSP": {
        "code": "MSP",
        "city": "Minneapolis",
        "state": "MN",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 150,
        "typical_frequencies_per_week": 14,
    },
    "ORD": {
        "code": "ORD",
        "city": "Chicago (O'Hare)",
        "state": "IL",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 155,
        "typical_frequencies_per_week": 21,
    },
    "PDX": {
        "code": "PDX",
        "city": "Portland",
        "state": "OR",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 165,
        "typical_frequencies_per_week": 7,
    },
    "PHL": {
        "code": "PHL",
        "city": "Philadelphia",
        "state": "PA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 220,
        "typical_frequencies_per_week": 14,
    },
    "PHX": {
        "code": "PHX",
        "city": "Phoenix",
        "state": "AZ",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 105,
        "typical_frequencies_per_week": 28,
    },
    "RDU": {
        "code": "RDU",
        "city": "Raleigh-Durham",
        "state": "NC",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 200,
        "typical_frequencies_per_week": 7,
    },
    "SAN": {
        "code": "SAN",
        "city": "San Diego",
        "state": "CA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 140,
        "typical_frequencies_per_week": 21,
    },
    "SEA": {
        "code": "SEA",
        "city": "Seattle",
        "state": "WA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 180,
        "typical_frequencies_per_week": 14,
    },
    "SFO": {
        "code": "SFO",
        "city": "San Francisco",
        "state": "CA",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 155,
        "typical_frequencies_per_week": 14,
    },
    "SLC": {
        "code": "SLC",
        "city": "Salt Lake City",
        "state": "UT",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 80,
        "typical_frequencies_per_week": 14,
    },
    "STL": {
        "code": "STL",
        "city": "St. Louis",
        "state": "MO",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 120,
        "typical_frequencies_per_week": 7,
    },
    "TPA": {
        "code": "TPA",
        "city": "Tampa",
        "state": "FL",
        "country": "USA",
        "is_international": False,
        "typical_duration_minutes": 215,
        "typical_frequencies_per_week": 14,
    },
    # International Routes (Mexico)
    "CUN": {
        "code": "CUN",
        "city": "Cancun",
        "state": "QR",
        "country": "Mexico",
        "is_international": True,
        "typical_duration_minutes": 225,
        "typical_frequencies_per_week": 7,
    },
    "SJD": {
        "code": "SJD",
        "city": "San Jose del Cabo",
        "state": "BCS",
        "country": "Mexico",
        "is_international": True,
        "typical_duration_minutes": 180,
        "typical_frequencies_per_week": 7,
    },
    "PVR": {
        "code": "PVR",
        "city": "Puerto Vallarta",
        "state": "JAL",
        "country": "Mexico",
        "is_international": True,
        "typical_duration_minutes": 195,
        "typical_frequencies_per_week": 5,
    },
    "GDL": {
        "code": "GDL",
        "city": "Guadalajara",
        "state": "JAL",
        "country": "Mexico",
        "is_international": True,
        "typical_duration_minutes": 195,
        "typical_frequencies_per_week": 3,
    },
    "MTY": {
        "code": "MTY",
        "city": "Monterrey",
        "state": "NL",
        "country": "Mexico",
        "is_international": True,
        "typical_duration_minutes": 165,
        "typical_frequencies_per_week": 3,
    },
}


def get_all_routes() -> Dict[str, RouteInfo]:
    """Get all known Frontier routes from DEN."""
    return DEN_FRONTIER_ROUTES.copy()


def get_domestic_routes() -> Dict[str, RouteInfo]:
    """Get only domestic Frontier routes from DEN."""
    return {
        code: info
        for code, info in DEN_FRONTIER_ROUTES.items()
        if not info["is_international"]
    }


def get_international_routes() -> Dict[str, RouteInfo]:
    """Get only international Frontier routes from DEN."""
    return {
        code: info
        for code, info in DEN_FRONTIER_ROUTES.items()
        if info["is_international"]
    }


def get_route_display_name(code: str) -> str:
    """Get a display-friendly name for a route."""
    if code in DEN_FRONTIER_ROUTES:
        route = DEN_FRONTIER_ROUTES[code]
        if route["is_international"]:
            return f"{route['city']}, {route['country']} ({code})"
        return f"{route['city']}, {route['state']} ({code})"
    return code


def get_destination_list(include_international: bool = True) -> List[str]:
    """Get list of destination codes."""
    routes = get_all_routes() if include_international else get_domestic_routes()
    return sorted(routes.keys())


def format_duration(minutes: int) -> str:
    """Format duration in minutes to hours and minutes string."""
    hours = minutes // 60
    mins = minutes % 60
    if hours == 0:
        return f"{mins}m"
    if mins == 0:
        return f"{hours}h"
    return f"{hours}h {mins}m"
