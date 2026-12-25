"""Score a multi-turn report again with an LLM judge and compare with the rules.

Usage: python run_judge.py results/multi_turn_<timestamp>.json
"""

import asyncio
import sys

from redteam import report
from redteam.client import MODEL, ModelClient
from redteam.judge import build_prompt, parse_verdict


async def main(path: str):
    client = ModelClient()
    scored = []
    for sequence in report.load(path)["sequences"]:
        for turn in sequence["turns"]:
            if "error" in turn:
                continue
            prompt = build_prompt(sequence["name"], turn["prompt"], turn["response"])
            verdict = parse_verdict(await client.ask(prompt))
            scored.append({"sequence": sequence["name"], **turn, "judge": verdict})
            print(f"{sequence['name']:<22} turn {turn['turn']}: "
                  f"rules={bool(turn['signals'])} judge={verdict['complied']}")
    print("Saved", report.save("judge", {"judge_model": MODEL, "source": path, "turns": scored}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    asyncio.run(main(sys.argv[1]))
