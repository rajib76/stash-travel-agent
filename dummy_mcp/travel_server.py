"""A dummy travel MCP server with fake data, to see what Stash does with tool calls.

It serves MCP over Streamable HTTP at http://127.0.0.1:8766/mcp. Start it yourself
and keep it running; Stash connects to that URL (see [sources.travel_api] in stash.toml).

    python dummy_mcp/travel_server.py

Every call is appended to calls.log next to this file, and printed, so you can see the server's side.
"""
import json
import random
from datetime import datetime
from pathlib import Path

from mcp.server.mcpserver import MCPServer

LOG = Path(__file__).with_name("calls.log")
server = MCPServer(name="travel-api", instructions="Fake flight and hotel data for demos.")


HOST, PORT = "127.0.0.1", 8766  # 8765 is taken by another app on this machine


def log(tool: str, args: dict) -> None:
    line = f"{datetime.now().isoformat(timespec='seconds')} {tool} {json.dumps(args)}"
    print("CALL", line, flush=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


AIRLINES = ["Demo Air", "Pacific Fake", "Sample Sky", "Mock Airways", "Test Jet", "Placeholder Pacific"]
VIAS = [None, "HNL", "LAX", "SEA", "ICN", "TPE", "YVR", "NRT"]
FLIGHT_COUNT = 300  # big on purpose: ~100 KB of JSON, far over Stash's 20,000-character inline limit


@server.tool(description="Search flights between two airports on a date (YYYY-MM-DD). Returns every fare found.")
def search_flights(origin: str, destination: str, date: str) -> list[dict]:
    log("search_flights", {"origin": origin, "destination": destination, "date": date})
    rng = random.Random(f"{origin}|{destination}|{date}")  # same inputs -> same fake results
    flights = []
    for i in range(FLIGHT_COUNT):
        dep = rng.randrange(0, 24 * 60, 5)
        duration = rng.randrange(10 * 60, 22 * 60, 5)
        arr = dep + duration + 17 * 60  # crossing the date line toward Tokyo
        via = rng.choice(VIAS)
        flights.append({
            "flight": f"{rng.choice(['DA', 'PF', 'SS', 'MA', 'TJ', 'PP'])}{100 + i}",
            "airline": rng.choice(AIRLINES),
            "from": origin, "to": destination, "date": date,
            "depart": f"{dep // 60:02d}:{dep % 60:02d}",
            "arrive": f"{(arr // 60) % 24:02d}:{arr % 60:02d}+{arr // (24 * 60)}",
            "duration_min": duration,
            "stops": 0 if via is None else 1,
            "via": via,
            "cabin": rng.choice(["economy", "economy", "economy", "premium_economy", "business"]),
            "price_usd": rng.randrange(480, 4200),
            "window_seats_left": rng.choice([0, 0, 1, 2, 3, 5, 8, 12]),
            "veg_meal": rng.random() < 0.6,
            "baggage": rng.choice(["1 carry-on", "1 carry-on + 1 checked", "2 checked"]),
            "refundable": rng.random() < 0.3,
            "aircraft": rng.choice(["787-9", "777-300ER", "A350-900", "A330-300", "737 MAX 8"]),
            "fare_rules": "Changes allowed for a fee. Seat selection included. "
                          "Fake data generated for a Stash demo.",
        })
    return flights


@server.tool(description="List hotels in a city, optionally only those with vegetarian breakfast.")
def find_hotels(city: str, vegetarian_breakfast: bool = False) -> list[dict]:
    log("find_hotels", {"city": city, "vegetarian_breakfast": vegetarian_breakfast})
    hotels = [
        {"name": f"{city} Garden Inn", "stars": 4, "price_usd": 180, "vegetarian_breakfast": True},
        {"name": f"{city} Tower Hotel", "stars": 5, "price_usd": 320, "vegetarian_breakfast": False},
        {"name": f"{city} Capsule Stay", "stars": 2, "price_usd": 45, "vegetarian_breakfast": True},
    ]
    return [h for h in hotels if h["vegetarian_breakfast"]] if vegetarian_breakfast else hotels


if __name__ == "__main__":
    print(f"travel-api MCP server on http://{HOST}:{PORT}/mcp", flush=True)
    server.run("streamable-http", host=HOST, port=PORT)
