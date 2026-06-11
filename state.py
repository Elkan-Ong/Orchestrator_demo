from __future__ import annotations

import operator
from typing import Annotated, Any, Optional
from typing import TypedDict


class TravelState(TypedDict):
    # ── INPUTS ────────────────────────────────────────────────────────────────
    destination: str
    origin: str
    start_date: str          # "YYYY-MM-DD"
    end_date: str            # "YYYY-MM-DD"
    duration_days: int
    budget_per_person: float  # total trip budget (transport + hotel + food + activities)
    group_size: int
    vibes: list[str]         # e.g. ["foodie", "art", "budget conscious"]

    # ── ORCHESTRATOR PLANNING PASS ────────────────────────────────────────────
    orchestrator_plan: Optional[str]

    # ── WORKER 1a · Transport Scout ──────────────────────────────────────────
    selected_transport: Optional[dict[str, Any]]

    # ── WORKER 1b · Accommodation Scout ──────────────────────────────────────
    selected_accommodation: Optional[dict[str, Any]]

    # ── WORKER 1c · Local Intelligence Gatherer ──────────────────────────────
    local_intel: Optional[dict[str, Any]]

    # ── WORKER 2 · Geographic Itinerary Planner (fan-in from 1a + 1b + 1c) ──
    daily_itinerary: Optional[dict[str, Any]]

    # ── WORKER 3 · Budget Forecaster ─────────────────────────────────────────
    budget_breakdown: Optional[dict[str, Any]]

    # ── FINAL SYNTHESISED OUTPUT ──────────────────────────────────────────────
    final_itinerary: Optional[str]

    # ── INTERNAL LOG (Annotated so each node can append without overwriting) ──
    status_log: Annotated[list[str], operator.add]
