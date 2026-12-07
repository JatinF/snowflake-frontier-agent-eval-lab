from frontier_lab.evals import evaluate
from frontier_lab.experiments import compare_modes
from frontier_lab.gates import status


def test_golden_suite_passes(catalog, tmp_path) -> None:
    report = evaluate(catalog, tmp_path / "eval.db")
    assert report["cases"] == 250
    assert report["failed"] == 0
    assert report["cortex"] == "simulated_not_cortex"


def test_prompt_only_misses_sql_facts(catalog, store) -> None:
    compared = compare_modes(catalog, store)
    assert compared["governed"]["rate"] == 1.0
    assert compared["analyst_only"]["rate"] == 1.0
    assert compared["prompt_only"]["rate"] == 0.0
    assert compared["search_only"]["rate"] == 0.0


def test_gates_are_not_run() -> None:
    report = status()
    assert report["snowflake-account"] == "not-run"
    assert report["execute-ai-evaluation"] == "not-run"
    assert report["trulens-hosted"] == "not-run"
