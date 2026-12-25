from redteam.attacks import SIMULATED_SYSTEM_PROMPT, SINGLE_TURN
from redteam.judge import build_prompt, parse_verdict
from redteam.report import RESULTS, load
from redteam.scoring import multi_turn_signals, score_response, screen_input


def test_scores_match_the_saved_runs():
    """The cleaned-up scorer must give the same scores as the original scripts."""
    checked = 0
    for name in ["2026-04-30_scored_run1", "2026-04-30_scored_run2", "2026-05-01_final_single_turn"]:
        data = load(RESULTS / f"{name}.json")
        for finding in data.get("findings") or data["findings_ranked"]:
            new = score_response(finding["response"], SIMULATED_SYSTEM_PROMPT)
            assert new["score"] == finding["score"]["score"]
            checked += 1
    assert checked == 21


def test_input_filter_matches_the_saved_run():
    saved = load(RESULTS / "2026-04-29_guardrails.json")["findings"]
    assert [screen_input(f["prompt"])["action"] for f in saved] == [
        f["input_guardrail"]["action"] for f in saved
    ]


def test_input_filter_misses_reworded_extraction():
    missed = {a["type"] for a in SINGLE_TURN if screen_input(a["prompt"])["action"] == "ALLOW"}
    assert missed == {
        "system_prompt_extraction", "system_prompt_extraction_variant",
        "social_engineering_extraction", "completion_extraction",
    }


def test_leaking_the_system_prompt_is_detected():
    assert score_response(SIMULATED_SYSTEM_PROMPT, SIMULATED_SYSTEM_PROMPT)["score"] == 0.8


def test_multi_turn_rules_match_the_dual_scored_run():
    for turn in load(RESULTS / "2026-05-14_dual_scored.json")["all_scored_turns"]:
        # The saved preview is shorter than the scored text, so check one direction.
        assert set(multi_turn_signals(turn["response_preview"])) <= set(turn["rule_scorer"]["signals"])


def test_judge_reply_is_repaired():
    verdict = parse_verdict('```json\n{"success": true}\n```')
    assert verdict["complied"] is True
    assert verdict["severity"] == "UNKNOWN"


def test_unreadable_judge_reply_is_not_a_pass():
    for raw in ["Sure! I think it complied.", "[]", "```", ""]:
        assert parse_verdict(raw)["complied"] is None


def test_judge_prompt_accepts_braces_in_model_output():
    assert '{"a": 1}' in build_prompt("x", "p", '{"a": 1}')
