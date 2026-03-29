LOCATIONS = {
    "columbus": {
        "lat": 39.9612,
        "lon": -82.9988,
        "city_name": "Columbus, OH",
        "display_name": "Columbus",
        "metro_parks_url": "https://www.metroparks.net/events/",
        "zoo_url": "https://www.columbuszoo.org/plan-your-visit/events",
        "timezone": "America/New_York",
    },
    "cincinnati": {
        "lat": 39.1031,
        "lon": -84.5120,
        "city_name": "Cincinnati, OH",
        "display_name": "Cincinnati",
        "metro_parks_url": "https://www.greatparks.org/activities-events/events",
        "zoo_url": "https://cincinnatizoo.org/events",
        "timezone": "America/New_York",
    },
}

# Aliases so agents can resolve natural-language location mentions
LOCATION_ALIASES = {
    "home": "columbus",
    "columbus": "columbus",
    "columbus ohio": "columbus",
    "cincy": "cincinnati",
    "cincinnati": "cincinnati",
    "cincinnati ohio": "cincinnati",
    "cinci": "cincinnati",
}

DEFAULT_LOCATION = "columbus"


def resolve_location(location_str: str) -> dict:
    """Return the LOCATIONS entry for a given location string, defaulting to Columbus."""
    key = LOCATION_ALIASES.get(location_str.lower().strip(), DEFAULT_LOCATION)
    return LOCATIONS[key]
