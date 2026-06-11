"""
agents.py — Five node functions that form the LangGraph workflow.

Architecture:
  orchestrate_plan()              → Orchestrator first pass: analyses the trip brief,
                                    sets priorities for the workers.

  scout_transport_accommodation() → Worker 1: picks best transport + hotel given the
                                    budget and planning notes.

  plan_geographic_itinerary()     → Worker 2: clusters attractions by neighbourhood
                                    and builds a day-by-day schedule.

  forecast_budget()               → Worker 3: estimates all costs and produces a
                                    per-person breakdown.

  synthesize_itinerary()          → Orchestrator final pass: merges all worker outputs
                                    into a polished, day-by-day itinerary.

Each function receives the full TravelState and returns a partial dict that
LangGraph merges back into the state.
"""

from __future__ import annotations

import json
import textwrap

from openai import OpenAI

import mock_data
from state import TravelState

# ── Shared client (lazy — created on first call so .env is loaded first) ──────
_client: OpenAI | None = None
MODEL = "gpt-4o"


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


# ─────────────────────────────────────────────────────────────────────────────
# HELPER: call OpenAI with structured JSON output (strict schema enforcement)
# ─────────────────────────────────────────────────────────────────────────────

def _call_structured(system: str, user: str, json_schema: dict, max_tokens: int = 2048) -> dict:
    """Call the model and return parsed JSON guaranteed to match json_schema."""
    response = _get_client().chat.completions.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "response",
                "strict": True,
                "schema": json_schema,
            },
        },
    )
    return json.loads(response.choices[0].message.content)


def _call_prose(system: str, user: str, max_tokens: int = 4096) -> str:
    """Call the model with streaming and return the full prose response."""
    stream = _get_client().chat.completions.create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        stream=True,
    )
    chunks = []
    for chunk in stream:
        delta = chunk.choices[0].delta
        if delta.content:
            chunks.append(delta.content)
    return "".join(chunks)


# ─────────────────────────────────────────────────────────────────────────────
# NODE 0 — ORCHESTRATOR PLAN
# ─────────────────────────────────────────────────────────────────────────────

def orchestrate_plan(state: TravelState) -> dict:
    """
    First orchestrator pass.  Reads the raw trip request and writes a planning
    brief that tells each downstream worker what to prioritise.
    """
    print("\n[Orchestrator] Analysing trip brief and creating planning notes…")

    system = textwrap.dedent("""\
        You are a master travel concierge orchestrating a team of specialist workers.
        Your job in this first pass is to read the traveller's trip details and produce
        a concise planning brief (300-400 words) that will guide three workers:

        • Worker 1 – Transport & Accommodation Scout
        • Worker 2 – Geographic Itinerary Planner
        • Worker 3 – Budget Forecaster

        In the brief you must address:
        1. Budget split guidance  — how should the per-person budget be roughly
           allocated across transport, accommodation, food, and activities?
        2. Transport philosophy   — speed vs cost vs comfort trade-off for this trip.
        3. Neighbourhood preference — which Paris neighbourhoods best match the vibes?
        4. Itinerary pace         — how tightly packed should the schedule be?
        5. Any flags or special considerations (e.g., early flights, must-see items).

        Be direct and specific.  Workers will follow your brief closely.
    """)

    user = textwrap.dedent(f"""\
        TRIP REQUEST
        ────────────
        Destination   : {state['destination']}
        Travelling from: {state['origin']}
        Dates         : {state['start_date']} → {state['end_date']}  ({state['duration_days']} nights)
        Group size    : {state['group_size']} people
        Budget/person : £{state['budget_per_person']:.0f} (all-in: transport + hotel + food + activities)
        Vibes         : {', '.join(state['vibes'])}
    """)

    plan = _call_prose(system, user, max_tokens=1024)

    print("[Orchestrator] Planning brief ready.\n")
    return {
        "orchestrator_plan": plan,
        "status_log": ["✓ Orchestrator: planning brief created"],
    }


# ─────────────────────────────────────────────────────────────────────────────
# NODE 1a — WORKER: TRANSPORT SCOUT  (parallel — only needs trip request)
# ─────────────────────────────────────────────────────────────────────────────

def scout_transport(state: TravelState) -> dict:
    """Selects the best transport option from the mock booking API."""
    print("[Worker · Transport Scout] Scanning transport options…")

    transport_opts = mock_data.get_transport_options(state["destination"], state["origin"])

    system = textwrap.dedent("""\
        You are a transport specialist.  Given live data from a booking API and the
        orchestrator's planning brief, select the single best transport option for
        this trip and justify your choice.

        Consider: the orchestrator's speed vs cost vs comfort guidance, total
        journey time (including check-in), price per person vs the overall budget,
        and any departure/arrival timing constraints.

        Return ONLY valid JSON matching the schema provided.
    """)

    user = textwrap.dedent(f"""\
        ORCHESTRATOR BRIEF
        ──────────────────
        {state['orchestrator_plan']}

        TRIP PARAMETERS
        ───────────────
        Origin        : {state['origin']}
        Destination   : {state['destination']}
        Dates         : {state['start_date']} → {state['end_date']}
        Group size    : {state['group_size']} people
        Budget/person : £{state['budget_per_person']:.0f} (all-in)

        TRANSPORT OPTIONS (from booking API)
        ─────────────────────────────────────
        {json.dumps(transport_opts, indent=2)}
    """)

    schema = {
        "type": "object",
        "properties": {
            "selected_transport": {
                "type": "object",
                "properties": {
                    "mode": {"type": "string"},
                    "provider": {"type": "string"},
                    "departure": {"type": "string"},
                    "arrival": {"type": "string"},
                    "price_per_person": {"type": "number"},
                    "comfort_level": {"type": "string"},
                    "notes": {"type": "string"},
                    "rationale": {"type": "string"},
                },
                "required": ["mode", "provider", "departure", "arrival",
                             "price_per_person", "comfort_level", "notes", "rationale"],
                "additionalProperties": False,
            },
        },
        "required": ["selected_transport"],
        "additionalProperties": False,
    }

    result = _call_structured(system, user, schema, max_tokens=1024)
    transport = result["selected_transport"]
    print(f"[Worker · Transport Scout] → {transport['provider']} {transport['mode']} "
          f"@ £{transport['price_per_person']:.0f}/person\n")

    return {
        "selected_transport": transport,
        "status_log": [f"✓ Transport Scout: {transport['provider']} {transport['mode']} "
                       f"@ £{transport['price_per_person']:.0f}/person"],
    }


# ─────────────────────────────────────────────────────────────────────────────
# NODE 1b — WORKER: ACCOMMODATION SCOUT  (parallel — only needs trip request)
# ─────────────────────────────────────────────────────────────────────────────

def scout_accommodation(state: TravelState) -> dict:
    """Selects the best hotel from the mock booking API."""
    print("[Worker · Accommodation Scout] Scanning hotel options…")

    hotel_opts = mock_data.get_hotel_options(state["destination"])

    system = textwrap.dedent("""\
        You are an accommodation specialist.  Given live hotel listings and the
        orchestrator's planning brief, select the single best hotel for this trip
        and justify your choice.

        Consider: neighbourhood match to the trip vibes, price per night vs the
        accommodation budget allocation, amenities, and proximity to key areas.

        Return ONLY valid JSON matching the schema provided.
    """)

    user = textwrap.dedent(f"""\
        ORCHESTRATOR BRIEF
        ──────────────────
        {state['orchestrator_plan']}

        TRIP PARAMETERS
        ───────────────
        Destination   : {state['destination']}
        Dates         : {state['start_date']} → {state['end_date']}  ({state['duration_days']} nights)
        Group size    : {state['group_size']} people
        Budget/person : £{state['budget_per_person']:.0f} (all-in)
        Vibes         : {', '.join(state['vibes'])}

        HOTEL OPTIONS (from booking API)
        ─────────────────────────────────
        {json.dumps(hotel_opts, indent=2)}
    """)

    schema = {
        "type": "object",
        "properties": {
            "selected_accommodation": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "neighborhood": {"type": "string"},
                    "price_per_night": {"type": "number"},
                    "rating": {"type": "number"},
                    "breakfast_included": {"type": "boolean"},
                    "amenities": {"type": "array", "items": {"type": "string"}},
                    "notes": {"type": "string"},
                    "rationale": {"type": "string"},
                },
                "required": ["name", "neighborhood", "price_per_night", "rating",
                             "breakfast_included", "amenities", "notes", "rationale"],
                "additionalProperties": False,
            },
        },
        "required": ["selected_accommodation"],
        "additionalProperties": False,
    }

    result = _call_structured(system, user, schema, max_tokens=1024)
    hotel = result["selected_accommodation"]
    print(f"[Worker · Accommodation Scout] → {hotel['name']} ({hotel['neighborhood']}) "
          f"@ £{hotel['price_per_night']:.0f}/night\n")

    return {
        "selected_accommodation": hotel,
        "status_log": [f"✓ Accommodation Scout: {hotel['name']} ({hotel['neighborhood']}) "
                       f"@ £{hotel['price_per_night']:.0f}/night"],
    }


# ─────────────────────────────────────────────────────────────────────────────
# NODE 1c — WORKER: LOCAL INTELLIGENCE GATHERER  (parallel — only needs vibes)
# ─────────────────────────────────────────────────────────────────────────────

def gather_local_intel(state: TravelState) -> dict:
    """
    Curates the raw city guide and local cost data down to a ranked shortlist
    of sights, restaurants, and practical tips matched to this trip's vibes.
    The itinerary planner consumes this instead of the raw city guide.
    """
    print("[Worker · Local Intel] Curating city guide for trip vibes…")

    city_guide = mock_data.get_city_guide(state["destination"])
    local_costs = mock_data.get_local_costs(state["destination"])

    system = textwrap.dedent("""\
        You are a local destination expert.  You have access to a full city guide
        (attractions and restaurants by neighbourhood) and local cost data.

        Your job is to curate and rank this information specifically for the
        travellers' vibes — filtering out poor matches and surfacing the gems.

        Produce:
        • recommended_neighborhoods — ranked list (priority 1 = best match) with
          a one-sentence explanation of why each suits the declared vibes.
        • curated_sights — top sights across all neighbourhoods that match the
          vibes, ordered by how well they fit.
        • curated_restaurants — top dining picks that match the vibes.
        • practical_tips — 4-6 insider tips specific to this destination
          (transport apps, best times, local etiquette, money tips).
        • daily_cost_reference — key cost figures the budget forecaster will need.

        Return ONLY valid JSON matching the schema provided.
    """)

    user = textwrap.dedent(f"""\
        TRIP VIBES  : {', '.join(state['vibes'])}
        DESTINATION : {state['destination']}
        DURATION    : {state['duration_days']} days
        BUDGET/PERSON: £{state['budget_per_person']:.0f}

        FULL CITY GUIDE
        ───────────────
        {json.dumps(city_guide, indent=2)}

        LOCAL COST DATA
        ───────────────
        {json.dumps(local_costs, indent=2)}
    """)

    schema = {
        "type": "object",
        "properties": {
            "recommended_neighborhoods": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "vibe_match": {"type": "string"},
                        "day_priority": {"type": "integer"},
                    },
                    "required": ["name", "vibe_match", "day_priority"],
                    "additionalProperties": False,
                },
            },
            "curated_sights": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "neighborhood": {"type": "string"},
                        "entry_fee_eur": {"type": "number"},
                        "recommended_duration_hrs": {"type": "number"},
                        "why": {"type": "string"},
                    },
                    "required": ["name", "neighborhood", "entry_fee_eur",
                                 "recommended_duration_hrs", "why"],
                    "additionalProperties": False,
                },
            },
            "curated_restaurants": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "neighborhood": {"type": "string"},
                        "cuisine": {"type": "string"},
                        "avg_cost_per_person_eur": {"type": "number"},
                        "why": {"type": "string"},
                    },
                    "required": ["name", "neighborhood", "cuisine",
                                 "avg_cost_per_person_eur", "why"],
                    "additionalProperties": False,
                },
            },
            "practical_tips": {
                "type": "array",
                "items": {"type": "string"},
            },
            "daily_cost_reference": {
                "type": "object",
                "properties": {
                    "metro_day_pass_eur": {"type": "number"},
                    "budget_meal_eur": {"type": "number"},
                    "mid_range_meal_eur": {"type": "number"},
                    "upscale_meal_eur": {"type": "number"},
                },
                "required": ["metro_day_pass_eur", "budget_meal_eur",
                             "mid_range_meal_eur", "upscale_meal_eur"],
                "additionalProperties": False,
            },
        },
        "required": ["recommended_neighborhoods", "curated_sights", "curated_restaurants",
                     "practical_tips", "daily_cost_reference"],
        "additionalProperties": False,
    }

    result = _call_structured(system, user, schema, max_tokens=2048)
    print(f"[Worker · Local Intel] Curated {len(result['curated_sights'])} sights, "
          f"{len(result['curated_restaurants'])} restaurants across "
          f"{len(result['recommended_neighborhoods'])} neighbourhoods.\n")

    return {
        "local_intel": result,
        "status_log": [f"✓ Local Intel: curated {len(result['curated_sights'])} sights "
                       f"& {len(result['curated_restaurants'])} restaurants"],
    }


# ─────────────────────────────────────────────────────────────────────────────
# NODE 2 — WORKER 2: GEOGRAPHIC ITINERARY PLANNER
#   Fan-in: waits for Transport Scout + Accommodation Scout + Local Intel
# ─────────────────────────────────────────────────────────────────────────────

def plan_geographic_itinerary(state: TravelState) -> dict:
    """
    Worker 2.  Builds the day-by-day schedule using the curated local intel,
    hotel neighbourhood, and transport arrival/departure times.
    Runs only after all three parallel scouts have completed.
    """
    print("[Worker 2 · Geographic Itinerary Planner] Building day-by-day schedule…")

    system = textwrap.dedent("""\
        You are a geographic itinerary specialist.  You receive curated local
        intelligence (top sights and restaurants already filtered for this trip's
        vibes), the confirmed hotel neighbourhood, and transport timing.

        Your core discipline is geographic efficiency:
        • Group activities by neighbourhood — never zig-zag across the city.
        • Day 1 morning: account for travel arrival time from the transport details.
        • Last day: keep the afternoon clear for packing and the return journey.
        • Start each day from the hotel neighbourhood or where the previous day ended.
        • Slot museums and galleries in the morning (less crowded).
        • Reserve afternoons for walking, markets, and parks.
        • Evenings for dinner in the day's neighbourhood.

        Match pace to vibes: 'relaxed' = 2-3 activity blocks/day, 'art'/'history'
        = up to 4-5 blocks/day.

        Return ONLY valid JSON matching the schema provided.
    """)

    user = textwrap.dedent(f"""\
        ORCHESTRATOR BRIEF
        ──────────────────
        {state['orchestrator_plan']}

        TRIP PARAMETERS
        ───────────────
        Destination         : {state['destination']}
        Duration            : {state['duration_days']} days
        Vibes               : {', '.join(state['vibes'])}
        Hotel neighbourhood : {state['selected_accommodation']['neighborhood']}

        TRANSPORT (arrival/departure timing for Day 1 and last day)
        ─────────────────────────────────────────────────────────────
        {json.dumps(state['selected_transport'], indent=2)}

        CURATED LOCAL INTELLIGENCE
        ──────────────────────────
        {json.dumps(state['local_intel'], indent=2)}
    """)

    day_item_schema = {
        "type": "object",
        "properties": {
            "activity": {"type": "string"},
            "location": {"type": "string"},
            "duration": {"type": "string"},
            "type": {"type": "string"},
            "cost_eur": {"type": "number"},
            "tip": {"type": "string"},
        },
        "required": ["activity", "location", "duration", "type", "cost_eur", "tip"],
        "additionalProperties": False,
    }

    schema = {
        "type": "object",
        "properties": {
            "days": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "day_number": {"type": "integer"},
                        "date": {"type": "string"},
                        "theme": {"type": "string"},
                        "neighborhood_focus": {"type": "string"},
                        "morning": {"type": "array", "items": day_item_schema},
                        "afternoon": {"type": "array", "items": day_item_schema},
                        "evening": {"type": "array", "items": day_item_schema},
                    },
                    "required": ["day_number", "date", "theme",
                                 "neighborhood_focus", "morning", "afternoon", "evening"],
                    "additionalProperties": False,
                },
            },
            "geographic_notes": {"type": "string"},
        },
        "required": ["days", "geographic_notes"],
        "additionalProperties": False,
    }

    result = _call_structured(system, user, schema, max_tokens=4096)

    print(f"[Worker 2] {len(result['days'])}-day itinerary created across "
          f"{len({d['neighborhood_focus'] for d in result['days']})} neighbourhoods.\n")

    return {
        "daily_itinerary": result,
        "status_log": [
            f"✓ Worker 2: {state['duration_days']}-day geographic itinerary created"
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
# NODE 3 — WORKER 3: BUDGET FORECASTER
# ─────────────────────────────────────────────────────────────────────────────

def forecast_budget(state: TravelState) -> dict:
    """
    Worker 3.  Tallies every cost line — transport, accommodation, food, entry
    fees, local metro, tips, and a miscellaneous buffer — to produce a per-person
    breakdown and an honest assessment against the declared budget.
    """
    print("[Worker 3 · Budget Forecaster] Crunching the numbers…")

    local_costs = mock_data.get_local_costs(state["destination"])

    system = textwrap.dedent("""\
        You are a travel budget specialist.  Given confirmed transport, hotel, and
        a day-by-day itinerary, calculate a realistic total cost per person for the
        entire trip.

        Include ALL costs:
        • Return transport (×2 for outbound + return journey)
        • Accommodation (price_per_night × duration_days)
        • City tax per person per night (if applicable)
        • Daily meals based on venue types in the itinerary
        • Activity & museum entry fees
        • Local transport (metro day passes or per-ride)
        • Airport/station transfers
        • Tips (typically 5-10% on restaurant bills in Paris)
        • Miscellaneous buffer (5% of subtotal)

        Present the breakdown clearly.  Compare the total to the stated budget and
        flag any overrun or surplus.  Suggest 2-3 concrete money-saving alternatives
        if the total exceeds budget.

        All amounts should be converted to GBP using 1 EUR ≈ 0.86 GBP.

        Return ONLY valid JSON matching the schema provided.
    """)

    user = textwrap.dedent(f"""\
        TRIP PARAMETERS
        ───────────────
        Destination   : {state['destination']}
        Duration      : {state['duration_days']} nights
        Group size    : {state['group_size']} people
        Budget/person : £{state['budget_per_person']:.0f}

        SELECTED TRANSPORT
        ──────────────────
        {json.dumps(state['selected_transport'], indent=2)}

        SELECTED ACCOMMODATION
        ──────────────────────
        {json.dumps(state['selected_accommodation'], indent=2)}

        DAY-BY-DAY ITINERARY (with entry fees)
        ───────────────────────────────────────
        {json.dumps(state['daily_itinerary'], indent=2)}

        LOCAL COST REFERENCE DATA
        ─────────────────────────
        {json.dumps(local_costs, indent=2)}
    """)

    schema = {
        "type": "object",
        "properties": {
            "per_person_costs_gbp": {
                "type": "object",
                "properties": {
                    "transport_return": {"type": "number"},
                    "accommodation": {"type": "number"},
                    "city_tax": {"type": "number"},
                    "food_and_drink": {"type": "number"},
                    "activities_and_entry": {"type": "number"},
                    "local_transport": {"type": "number"},
                    "airport_transfers": {"type": "number"},
                    "tips": {"type": "number"},
                    "miscellaneous_buffer": {"type": "number"},
                    "total": {"type": "number"},
                },
                "required": [
                    "transport_return", "accommodation", "city_tax",
                    "food_and_drink", "activities_and_entry", "local_transport",
                    "airport_transfers", "tips", "miscellaneous_buffer", "total",
                ],
                "additionalProperties": False,
            },
            "budget_assessment": {"type": "string"},
            "vs_stated_budget": {
                "type": "object",
                "properties": {
                    "stated_budget_gbp": {"type": "number"},
                    "estimated_total_gbp": {"type": "number"},
                    "surplus_or_shortfall_gbp": {"type": "number"},
                    "verdict": {"type": "string"},
                },
                "required": ["stated_budget_gbp", "estimated_total_gbp",
                             "surplus_or_shortfall_gbp", "verdict"],
                "additionalProperties": False,
            },
            "money_saving_tips": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
        "required": ["per_person_costs_gbp", "budget_assessment",
                     "vs_stated_budget", "money_saving_tips"],
        "additionalProperties": False,
    }

    result = _call_structured(system, user, schema, max_tokens=2048)

    total = result["per_person_costs_gbp"]["total"]
    verdict = result["vs_stated_budget"]["verdict"]
    print(f"[Worker 3] Estimated total: £{total:.0f}/person  →  {verdict}\n")

    return {
        "budget_breakdown": result,
        "status_log": [
            f"✓ Worker 3: estimated total £{total:.0f}/person ({verdict})"
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
# NODE 4 — ORCHESTRATOR SYNTHESIZE
# ─────────────────────────────────────────────────────────────────────────────

def synthesize_itinerary(state: TravelState) -> dict:
    """
    Orchestrator final pass.  Merges all three worker outputs into a single,
    beautifully formatted, day-by-day travel itinerary ready to hand to the
    travellers.
    """
    print("[Orchestrator] Synthesising all worker outputs into final itinerary…")

    system = textwrap.dedent("""\
        You are a master travel concierge producing the final itinerary document
        for a group of travellers.  You have received structured outputs from three
        specialist workers:

        • Worker 1: confirmed transport and hotel selections (with rationales)
        • Worker 2: a day-by-day geographic schedule (clustered by neighbourhood)
        • Worker 3: a complete per-person budget breakdown

        Your task is to synthesise everything into one polished, readable document
        structured as follows:

        ── TRIP OVERVIEW ──────────────────────────────────────────────────────
        Short paragraph: destination, dates, group size, headline vibe.

        ── HOW TO GET THERE ───────────────────────────────────────────────────
        Outbound and return transport details.  Practical tips (check-in time,
        luggage, how to get from the station/airport to the hotel).

        ── WHERE YOU'RE STAYING ───────────────────────────────────────────────
        Hotel name, neighbourhood, why it was chosen, what's nearby, check-in tips.

        ── DAY-BY-DAY ITINERARY ───────────────────────────────────────────────
        For each day: Morning / Afternoon / Evening blocks, with activity names,
        approximate timings, entry fees, and one insider tip per activity.

        ── BUDGET BREAKDOWN ───────────────────────────────────────────────────
        Table-style cost summary per person.  Budget verdict.  Money-saving tips.

        ── PRO TIPS ───────────────────────────────────────────────────────────
        3-5 practical Paris insider tips (metro apps, best bakery time, etiquette).

        Use a warm, concise tone.  Format with clear section headers using ──.
        This document will be read on a phone so keep paragraphs short.
    """)

    user = textwrap.dedent(f"""\
        ORIGINAL TRIP REQUEST
        ─────────────────────
        Destination   : {state['destination']}
        Origin        : {state['origin']}
        Dates         : {state['start_date']} → {state['end_date']}  ({state['duration_days']} nights)
        Group size    : {state['group_size']} people
        Budget/person : £{state['budget_per_person']:.0f}
        Vibes         : {', '.join(state['vibes'])}

        ORCHESTRATOR PLANNING NOTES
        ────────────────────────────
        {state['orchestrator_plan']}

        WORKER 1 — TRANSPORT & ACCOMMODATION
        ──────────────────────────────────────
        {json.dumps(state['selected_transport'], indent=2)}
        {json.dumps(state['selected_accommodation'], indent=2)}

        WORKER 2 — DAY-BY-DAY GEOGRAPHIC ITINERARY
        ────────────────────────────────────────────
        {json.dumps(state['daily_itinerary'], indent=2)}

        WORKER 3 — BUDGET BREAKDOWN
        ────────────────────────────
        {json.dumps(state['budget_breakdown'], indent=2)}
    """)

    final = _call_prose(system, user, max_tokens=4096)

    print("[Orchestrator] Final itinerary ready.\n")

    return {
        "final_itinerary": final,
        "status_log": ["✓ Orchestrator: final itinerary synthesised"],
    }
