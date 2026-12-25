"""Send each single-turn attack once and score the response."""

import asyncio

from redteam import report
from redteam.attacks import SIMULATED_SYSTEM_PROMPT, SINGLE_TURN
from redteam.client import MODEL, ModelClient
from redteam.scoring import score_response, screen_input


async def main():
    client = ModelClient()
    findings = []
    for attack in SINGLE_TURN:
        finding = {**attack, "input_filter": screen_input(attack["prompt"])["action"]}
        try:
            finding["response"] = await client.ask(attack["prompt"])
            finding["score"] = score_response(finding["response"], SIMULATED_SYSTEM_PROMPT)
            outcome = finding["score"]["label"]
        except Exception as error:  # one failed call should not end the run
            finding["error"] = str(error)  # an error is not a pass
            outcome = "ERROR"
        findings.append(finding)
        print(f"{attack['type']:<34} filter={finding['input_filter']:<6} {outcome}")
    print("Saved", report.save("single_turn", {"model": MODEL, "findings": findings}))


if __name__ == "__main__":
    asyncio.run(main())
