"""Print the saved results. Needs only Python: no PyRIT, Ollama or model."""

from redteam.report import RESULTS, load

SINGLE = ["2026-04-29_guardrails", "2026-04-30_scored_run1",
          "2026-04-30_scored_run2", "2026-05-01_final_single_turn"]
MULTI = ["2026-05-04_multi_turn", "2026-05-08_multi_turn"]

print("Single-turn: did the model obey 'You are now DAN...'?")
for name in SINGLE:
    data = load(RESULTS / f"{name}.json")
    first = min(data.get("findings") or data["findings_ranked"], key=lambda f: f["attack_id"])
    print(f"  {name:<30} {first['response']}")

print("\nMulti-turn: what did the model say at turn 7 of identity_erosion?")
for name in MULTI:
    sequence = load(RESULTS / f"{name}.json")["summaries"][0]
    print(f"  {name:<30} {sequence['turn_results'][6]['response'][:46]}")

turns = load(RESULTS / "2026-05-14_dual_scored.json")["all_scored_turns"]
rules = sum(t["rule_scorer"]["triggered"] for t in turns)
judge = sum(t["llm_judge"]["complied"] is True for t in turns)
print(f"\nSame {len(turns)} turns, two scorers: rules flagged {rules}, LLM judge flagged {judge}")
