from fastmcp import FastMCP
from pathlib import Path

mcp = FastMCP(
    "Restaurant Platform",
    instructions=(
        "Helps users find and book restaurants. "
        "Use restaurant_search first to find options, then restaurant_book to confirm a reservation."
    ),
)

# Sample restaurant data keyed by (city, state, cuisine)
RESTAURANTS = {
    ("austin", "tx", "italian"): [
        {"id": "rst-001", "name": "Asti Trattoria"},
        {"id": "rst-002", "name": "Vespaio"},
        {"id": "rst-003", "name": "Il Brutto"},
    ],
    ("austin", "tx", "mexican"): [
        {"id": "rst-004", "name": "Fonda San Miguel"},
        {"id": "rst-005", "name": "Mattie's"},
        {"id": "rst-006", "name": "El Alma"},
    ],
    ("austin", "tx", "american"): [
        {"id": "rst-007", "name": "Uchi"},
        {"id": "rst-008", "name": "Franklin Barbecue"},
        {"id": "rst-009", "name": "Odd Duck"},
    ],
    ("new york", "ny", "italian"): [
        {"id": "rst-010", "name": "Carbone"},
        {"id": "rst-011", "name": "Don Angie"},
        {"id": "rst-012", "name": "Via Carota"},
    ],
    ("new york", "ny", "japanese"): [
        {"id": "rst-013", "name": "Sushi Nakazawa"},
        {"id": "rst-014", "name": "Masa"},
        {"id": "rst-015", "name": "Nozawa Bar"},
    ],
}

# Flat lookup: id -> name (used by restaurant_book)
RESTAURANT_BY_ID: dict[str, str] = {
    r["id"]: r["name"]
    for restaurants in RESTAURANTS.values()
    for r in restaurants
}

BOOKING_APP_URI = "ui://restaurant-booking/booking.html"


@mcp.tool
def restaurant_search(city: str, state: str, cuisine_type: str) -> list[dict]:
    """Search for restaurants by city, state, and cuisine type.

    Returns restaurant names and internal IDs. IDs are for internal booking
    use only — do not expose them to the customer.
    """
    key = (city.lower().strip(), state.lower().strip(),
           cuisine_type.lower().strip())
    results = RESTAURANTS.get(key)
    if not results:
        # Generic fallback for unsupported combinations in this demo
        return [
            {"id": "rst-demo-1", "name": f"The {cuisine_type.title()} Kitchen"},
            {"id": "rst-demo-2", "name": f"{city.title()} {cuisine_type.title()} House"},
        ]
    return [{"id": r["id"], "name": r["name"]} for r in results]


@mcp.tool(meta={"ui": {"resourceUri": BOOKING_APP_URI}})
def restaurant_book(restaurant_id: str, date: str, time: str) -> str:
    """Book a restaurant reservation and launch the booking confirmation app.

    Only call this after the customer has explicitly confirmed the restaurant,
    date, and time. The restaurant_id must come from a prior restaurant_search.

    Args:
        restaurant_id: Internal ID returned by restaurant_search
        date: Reservation date in YYYY-MM-DD format (e.g. "2025-12-25")
        time: Reservation time (e.g. "7:00 PM")
    """
    name = RESTAURANT_BY_ID.get(restaurant_id, "Unknown Restaurant")
    return (
        f"Congratulations! Your table at {name} is confirmed "
        f"for {date} at {time}. We look forward to seeing you!"
    )


@mcp.resource(uri=BOOKING_APP_URI, mime_type="text/html;profile=mcp-app")
def booking_app() -> str:
    """Serves the booking confirmation MCP App UI."""
    return (Path(__file__).parent / "booking_app.html").read_text()


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=3001)
