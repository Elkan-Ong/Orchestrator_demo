"""
graph.py — Defines and compiles the LangGraph StateGraph.

Orchestrator Pattern (3-way parallel fan-out → fan-in)
────────────────────────────────────────────────────────

  ┌─────────────────────────────────────────────────────────────────┐
  │                       ORCHESTRATOR                              │
  │         reads trip request → writes planning brief             │
  └──────┬─────────────────────┬──────────────────────┬────────────┘
         │                     │                      │
         ▼                     ▼                      ▼
  ┌─────────────┐    ┌──────────────────┐    ┌──────────────────┐
  │  Transport  │    │  Accommodation   │    │  Local Intel     │
  │  Scout      │    │  Scout           │    │  Gatherer        │
  │             │    │                  │    │                  │
  │ only needs: │    │ only needs:      │    │ only needs:      │
  │ origin/dest │    │ dest/dates/vibes │    │ dest/vibes       │
  └──────┬──────┘    └────────┬─────────┘    └────────┬─────────┘
         │                    │                        │
         └────────────────────┴────────────────────────┘
                              │  fan-in: all three must finish
                              ▼
                 ┌────────────────────────┐
                 │  Geographic Itinerary  │  now has hotel neighbourhood,
                 │  Planner               │  transport timing, curated intel
                 └────────────┬───────────┘
                              │
                              ▼
                 ┌────────────────────────┐
                 │  Budget Forecaster     │  has all costs + itinerary
                 └────────────┬───────────┘
                              │
                              ▼
                 ┌────────────────────────┐
                 │  ORCHESTRATOR          │  synthesise → final itinerary
                 └────────────────────────┘

How the fan-in works
────────────────────
LangGraph counts incoming edges per node at compile time.
plan_geographic_itinerary has THREE incoming edges, so the runtime holds it
in a pending queue and only schedules it once all three scouts have written
their results into the shared TravelState.

Each scout writes to a distinct state key — no merge conflicts:
  scout_transport       → selected_transport
  scout_accommodation   → selected_accommodation
  gather_local_intel    → local_intel

plan_geographic_itinerary then reads all three keys, which are guaranteed
populated by the time it runs.
"""

from langgraph.graph import END, START, StateGraph

from agents import (
    forecast_budget,
    gather_local_intel,
    orchestrate_plan,
    plan_geographic_itinerary,
    scout_accommodation,
    scout_transport,
    synthesize_itinerary,
)
from state import TravelState


def build_graph():
    """Construct and compile the travel concierge workflow."""

    workflow = StateGraph(TravelState)

    # ── Register nodes ──────────────────────────────────────────────────────
    workflow.add_node("orchestrate_plan",          orchestrate_plan)
    workflow.add_node("scout_transport",           scout_transport)
    workflow.add_node("scout_accommodation",       scout_accommodation)
    workflow.add_node("gather_local_intel",        gather_local_intel)
    workflow.add_node("plan_geographic_itinerary", plan_geographic_itinerary)
    workflow.add_node("forecast_budget",           forecast_budget)
    workflow.add_node("synthesize_itinerary",      synthesize_itinerary)

    # ── Fan-out: orchestrator dispatches all three scouts in parallel ────────
    workflow.add_edge(START,                "orchestrate_plan")
    workflow.add_edge("orchestrate_plan",   "scout_transport")
    workflow.add_edge("orchestrate_plan",   "scout_accommodation")
    workflow.add_edge("orchestrate_plan",   "gather_local_intel")

    # ── Fan-in: itinerary planner waits for all three scouts ─────────────────
    workflow.add_edge("scout_transport",           "plan_geographic_itinerary")
    workflow.add_edge("scout_accommodation",       "plan_geographic_itinerary")
    workflow.add_edge("gather_local_intel",        "plan_geographic_itinerary")

    # ── Sequential tail ──────────────────────────────────────────────────────
    workflow.add_edge("plan_geographic_itinerary", "forecast_budget")
    workflow.add_edge("forecast_budget",           "synthesize_itinerary")
    workflow.add_edge("synthesize_itinerary",      END)

    return workflow.compile()
