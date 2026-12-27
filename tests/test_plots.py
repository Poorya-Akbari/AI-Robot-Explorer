import pandas as pd
import pytest

from src.evaluation.plots import summarize, METRICS


def results():
    rows = []
    for policy in ["OPTIMISTIC", "SMART_FRONTIER"]:
        for name in ["shared", "other"]:
            won = policy == "OPTIMISTIC" or name == "shared"
            rows.append(dict(map_id=name, algorithm="ASTAR", policy=policy,
                             status="SUCCESS" if won else "BUDGET_EXHAUSTED",
                             **{k: 8 if name == "shared" else 20 for k in METRICS}))
    return pd.DataFrame(rows)


def test_paired_distances():
    summary, paired = summarize(results())
    assert set(paired.map_id) == {"shared"}
    assert summary.mean_distance.tolist() == [8, 8]
    assert summary.success_pct.tolist() == [100, 50]


def test_no_shared_success():
    data = results()
    data["status"] = "UNREACHABLE"
    summary, paired = summarize(data)
    assert paired.empty
    assert summary.mean_distance.isna().all()


def test_incomplete_pairs():
    with pytest.raises(ValueError):
        summarize(results().iloc[:-1])


def test_duplicate_trials():
    with pytest.raises(ValueError):
        summarize(pd.concat([results(), results()]))
