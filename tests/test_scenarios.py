from memeval.scenarios import SCENARIOS


def test_all_scenarios_have_required_fields():
    required = {"name", "turns", "query", "ground_truth", "category"}
    for s in SCENARIOS:
        assert required.issubset(s.keys()), f"{s['name']} missing fields"
        assert len(s["turns"]) >= 2, f"{s['name']} needs at least 2 turns"
        assert s["query"].strip(), f"{s['name']} has empty query"
        assert s["ground_truth"].strip(), f"{s['name']} has empty ground_truth"


def test_scenario_count():
    assert len(SCENARIOS) == 5


def test_scenario_names_unique():
    names = [s["name"] for s in SCENARIOS]
    assert len(names) == len(set(names))
