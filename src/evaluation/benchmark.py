"""One independent simulation per map, planner and exploration policy."""

import csv
from pathlib import Path
from statistics import median
from time import perf_counter

from src.config import DEFAULT_CONFIG
from src.evaluation.metrics import Metrics
from src.simulation import ExplorationPolicy, Simulation


def run_once(grid, algorithm, policy, max_steps=DEFAULT_CONFIG.MAX_STEPS):
    """Time the control loop, excluding setup, graphics, CSV and summaries."""
    sim = Simulation(grid, algorithm=algorithm, policy=policy, max_steps=max_steps)
    sim.start()
    start = perf_counter()
    for _ in range(max_steps):
        sim.step()
        if sim.is_finished():
            break
    elapsed_ms = (perf_counter() - start) * 1000

    if not sim.is_finished():
        raise RuntimeError("The simulation did not terminate within max_steps.")

    row = Metrics.get_summary(sim)
    row["simulation_time_ms"] = elapsed_ms
    row["max_steps"] = max_steps
    return row


def benchmark(scenarios, algorithms, max_steps=DEFAULT_CONFIG.MAX_STEPS):
    """A scenario is (map_id, seed, grid). Each static map is shared read-only."""
    results = []
    for map_id, seed, grid in scenarios:
        obstacles = sum(
            grid.is_obstacle((r, c))
            for r in range(grid.rows)
            for c in range(grid.cols)
        )
        for algorithm in algorithms:
            for policy in ExplorationPolicy:
                result = run_once(grid, algorithm, policy, max_steps)
                results.append({
                    "map_id": map_id, "seed": seed,
                    "rows": grid.rows, "cols": grid.cols,
                    "start": str(grid.start), "goal": str(grid.goal),
                    "obstacles": obstacles,
                    **result,
                })
    return results


def summarize_repeats(samples, repeats):
    """Keep the original unit of analysis: one row per map and method."""
    if repeats < 1 or not samples:
        raise ValueError("Expected at least one trial.")
    timings = ("simulation_time_ms", "planning_time_ms")
    groups = {}
    for sample in samples:
        key = (sample["map_id"], sample["algorithm"], sample["policy"])
        groups.setdefault(key, []).append(sample)

    results = []
    expected = list(range(1, repeats + 1))
    for key, group in groups.items():
        if sorted(row["trial"] for row in group) != expected:
            raise ValueError(f"Missing or duplicate trial for {key}")
        first = group[0]
        for field in first:
            if field not in (*timings, "trial"):
                if any(row[field] != first[field] for row in group):
                    raise ValueError(f"Inconsistent {field} across trials for {key}")
        result = dict(first)
        del result["trial"]
        for field in timings:
            result[field] = median(row[field] for row in group)
        result["repeats"] = repeats
        results.append(result)
    return results


def save_csv(results, path):
    """Save raw results for Excel. Never overwrite an earlier run."""
    if not results:
        raise ValueError("No results to export.")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    return path
