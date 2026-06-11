"""
main.py — Entry point for the Personal Travel Concierge demo.

Run:
    python main.py

Make sure ANTHROPIC_API_KEY is set in your environment (or a .env file).

The demo plans a 3-night weekend trip to Paris for a group of 4, starting
from London, with a £600/person budget and a mix of foodie + art vibes.
Swap any of the fields below to customise the request.
"""

from __future__ import annotations

import os
from datetime import date, timedelta

from dotenv import load_dotenv

from graph import build_graph
from state import TravelState

load_dotenv()

if not os.environ.get("OPENAI_API_KEY"):
    raise EnvironmentError(
        "OPENAI_API_KEY is not set. "
        "Export it or add it to a .env file in this directory."
    )


def print_separator(label: str = "") -> None:
    width = 70
    if label:
        pad = (width - len(label) - 2) // 2
        print(f"\n{'─' * pad} {label} {'─' * pad}")
    else:
        print("\n" + "─" * width)


def main() -> None:
    # ── Trip parameters ──────────────────────────────────────────────────────
    start = date(2025, 9, 5)
    end   = date(2025, 9, 8)

    trip_request: TravelState = {
        # Required inputs
        "destination":       "Paris",
        "origin":            "London",
        "start_date":        start.isoformat(),
        "end_date":          end.isoformat(),
        "duration_days":     (end - start).days,
        "budget_per_person": 600.0,
        "group_size":        4,
        "vibes":             ["foodie", "art", "history", "relaxed"],

        # Worker outputs — populated by the graph
        "orchestrator_plan":     None,
        "selected_transport":    None,
        "selected_accommodation": None,
        "daily_itinerary":       None,
        "budget_breakdown":      None,
        "final_itinerary":       None,

        # Internal progress log
        "status_log": [],
    }

    # ── Build and run the graph ───────────────────────────────────────────────
    print_separator("PERSONAL TRAVEL CONCIERGE")
    print(
        f"  Planning a {trip_request['duration_days']}-night trip to "
        f"{trip_request['destination']} for {trip_request['group_size']} people\n"
        f"  {trip_request['start_date']} → {trip_request['end_date']}  |  "
        f"£{trip_request['budget_per_person']:.0f}/person  |  "
        f"Vibes: {', '.join(trip_request['vibes'])}"
    )
    print_separator()

    graph = build_graph()
    final_state: TravelState = graph.invoke(trip_request)

    # ── Print workflow log ────────────────────────────────────────────────────
    print_separator("WORKFLOW LOG")
    for entry in final_state["status_log"]:
        print(f"  {entry}")

    # ── Print final itinerary ─────────────────────────────────────────────────
    print_separator("FINAL ITINERARY")
    print(final_state["final_itinerary"])
    print_separator()


if __name__ == "__main__":
    main()
