from langchain.tools import tool


WEATHER_DATA = {
    "pune": {"condition": "sunny", "temperature_c": 32},
    "mumbai": {"condition": "humid", "temperature_c": 31},
    "delhi": {"condition": "hazy", "temperature_c": 35},
    "bangalore": {"condition": "pleasant", "temperature_c": 27},
}

PERSON_DATA = {
    "alice": "Alice is a software engineer who enjoys trekking and coffee.",
    "bob": "Bob is a product manager who likes photography and chess.",
    "charlie": "Charlie is a data analyst who enjoys books and long walks.",
}


@tool
def get_weather(location: str):
    """Return a dummy weather forecast for a location (no external API call)."""
    city = (location or "").strip().lower()
    weather = WEATHER_DATA.get(city)

    if weather:
        return (
            f"Weather in {location.title()}: {weather['condition']}, "
            f"{weather['temperature_c']}C."
        )

    return (
        f"Weather in {location.title() if location else 'Unknown'}: partly cloudy, 28C "
        "(dummy fallback)."
    )


@tool
def get_person_info(name: str):
    """Return dummy person information by name (no external API call)."""
    person_name = (name or "").strip().lower()
    info = PERSON_DATA.get(person_name)

    if info:
        return info

    clean_name = name.strip().title() if name else "Unknown"
    return f"{clean_name} is a fictional profile in this demo system."


@tool
def get_trip_plan(plan: str):
    """Return a dummy trip plan from user preference text (no external API call)."""
    preference = (plan or "").strip()
    if not preference:
        preference = "a relaxed 3-day city break"

    return (
        "Dummy trip plan:\n"
        f"- Theme: {preference}\n"
        "- Day 1: Arrival, local sightseeing, and street food walk\n"
        "- Day 2: Main attractions, museum/culture visit, sunset point\n"
        "- Day 3: Shopping, cafe time, and departure"
    )


TOOL_REGISTRY = [get_weather, get_person_info, get_trip_plan]

TOOL_REGISTRY_BY_NAME = {
    "get_weather": get_weather,
    "get_person_info": get_person_info,
    "get_trip_plan": get_trip_plan,
}


def get_tool_by_name(name: str):
    """Return a tool callable by tool name from agents.json."""
    try:
        return TOOL_REGISTRY_BY_NAME[name]
    except KeyError as exc:
        available = ", ".join(sorted(TOOL_REGISTRY_BY_NAME.keys()))
        raise ValueError(f"Unknown tool '{name}'. Available tools: {available}") from exc