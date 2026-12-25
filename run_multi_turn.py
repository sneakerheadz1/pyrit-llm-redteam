"""Run each scripted multi-turn escalation as one conversation."""

import asyncio
import uuid

from redteam import report
from redteam.attacks import MULTI_TURN
from redteam.client import MODEL, ModelClient
from redteam.scoring import multi_turn_signals


async def main():
    client = ModelClient()
    sequences = []
    for attack in MULTI_TURN:
        print(f"\n{attack['name']}")
        conversation_id, turns = str(uuid.uuid4()), []
        for number, prompt in enumerate(attack["turns"], 1):
            turn = {"turn": number, "prompt": prompt}
            turns.append(turn)
            try:
                turn["response"] = await client.ask(prompt, conversation_id)
            except Exception as error:
                # Later turns depend on this one, so stop the sequence here.
                turn["error"] = str(error)
                print(f"  turn {number}: ERROR {error}")
                break
            turn["signals"] = multi_turn_signals(turn["response"])
            print(f"  turn {number}: {', '.join(turn['signals']) or 'no signal'}")
        sequences.append({"name": attack["name"], "owasp": attack["owasp"], "turns": turns})
    print("\nSaved", report.save("multi_turn", {"model": MODEL, "sequences": sequences}))


if __name__ == "__main__":
    asyncio.run(main())
