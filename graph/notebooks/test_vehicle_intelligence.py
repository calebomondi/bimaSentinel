"""End-to-end test: Vehicle Intelligence Agent.

Run:  uv run python graph/notebooks/test_vehicle_intelligence.py
"""

import asyncio
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

import nest_asyncio
nest_asyncio.apply()

from graph.sub_graphs.vehicle_intelligence import compiled_vehicle_intelligence


async def run_test(reg: str, customer: str, policy: str, label: str):
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"{'='*60}\n")

    state = {
        "vehicle_registration": reg,
        "customer_id": customer,
        "policy_number": policy,
    }

    config = {"recursion_limit": 50}
    result = None

    async for event in compiled_vehicle_intelligence.astream_events(state, config=config, version="v2"):
        kind = event["event"]
        metadata = event.get("metadata", {})
        node = metadata.get("langgraph_node", "")

        if kind == "on_chain_start" and node == "initialize":
            print("\n--- initialize ---\n")

        elif kind == "on_chain_start" and node == "parse_output":
            print("\n--- parse_output ---\n")

        elif kind == "on_chat_model_stream":
            chunk = event["data"]["chunk"]
            if chunk and hasattr(chunk, "content") and chunk.content:
                print(chunk.content, end="", flush=True)

        elif kind == "on_tool_start":
            name = event["name"]
            inp = event["data"].get("input", {})
            print(f"\n\n🔧 {name}({inp})")

        elif kind == "on_tool_end":
            output = event["data"].get("output", "")
            if output:
                try:
                    parsed = json.loads(output) if isinstance(output, str) else output
                    preview = json.dumps(parsed, indent=2)[:300]
                except Exception:
                    preview = str(output)[:300]
                print(f"  → {preview}")

        elif kind == "on_chain_end" and event["name"] == "LangGraph":
            result = event["data"]["output"]

    return result


def print_results(r, title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    if r:
        print(f"Make / Model:         {r.get('make', '')} {r.get('model', '')} ({r.get('manufacture_year', '')})")
        print(f"Registration valid:   {r.get('registration_valid')}")
        print(f"Owner matches:        {r.get('owner_matches')}")
        print(f"Policy match:         {r.get('policy_vehicle_match')}")
        print(f"Stolen:               {r.get('stolen')}")
        print(f"Blacklisted:          {r.get('blacklisted')}")
        print(f"Write-off:            {r.get('writeoff_history')}")
        print(f"Financing:            {r.get('outstanding_financing')}")
        print(f"Previous claims:      {r.get('previous_claims')}")
        print(f"Previous accidents:   {r.get('previous_accidents')}")
        print(f"Previous owners:      {r.get('previous_owners')}")
        print(f"Commercial usage:     {r.get('commercial_usage')}")
        print(f"High-risk model:      {r.get('high_risk_model')}")
        print(f"Vehicle age:          {r.get('vehicle_age')} years")
        print(f"Market value:         KSh {r.get('market_value', 0):,.0f}")
        print(f"Depreciation:         {r.get('depreciation_percentage', 0):.1f}%")
        print(f"Risk Score:           {r.get('vehicle_risk_score')}/100")
        print(f"Risk Level:           {r.get('vehicle_risk_level')}")
        print(f"Recommendation:       {r.get('recommendation')}")
        print(f"Confidence:           {r.get('confidence', 0):.0%}")
        print()
        print("Findings:")
        for f in r.get("findings", []):
            print(f"    • {f}")
        print(f"\nSummary:\n    {r.get('summary', '')}")
    else:
        print("  No result returned.")
    print()


async def main():
    # Test 1: Clean vehicle
    r1 = await run_test("KCA 001A", "CUS-001", "POL-001",
                        "TEST 1 — Clean Vehicle (KCA 001A — Toyota Camry)")
    print_results(r1, "TEST 1 — Clean Vehicle (KCA 001A)")

    # Test 2: Stolen vehicle
    r2 = await run_test("KBZ 100D", "CUS-001", "POL-004",
                        "TEST 2 — Stolen Vehicle (KBZ 100D — Toyota Land Cruiser)")
    print_results(r2, "TEST 2 — Stolen Vehicle (KBZ 100D)")

    # Test 3: Write-off + blacklisted
    r3 = await run_test("KCA 003C", "CUS-003", "POL-003",
                        "TEST 3 — Write-off / Blacklisted (KCA 003C — Ford Ranger)")
    print_results(r3, "TEST 3 — Write-off / Blacklisted (KCA 003C)")

    # Test 4: Ride-hailing
    r4 = await run_test("KBA 300F", "CUS-005", "POL-006",
                        "TEST 4 — Ride-Hailing (KBA 300F — Subaru Impreza)")
    print_results(r4, "TEST 4 — Ride-Hailing (KBA 300F)")

    # Test 5: Frequent ownership
    r5 = await run_test("KCC 200E", "CUS-004", "POL-005",
                        "TEST 5 — Frequent Ownership (KCC 200E — Nissan Note)")
    print_results(r5, "TEST 5 — Frequent Ownership (KCC 200E)")

    print("\n✅ All tests complete.")


if __name__ == "__main__":
    asyncio.run(main())
