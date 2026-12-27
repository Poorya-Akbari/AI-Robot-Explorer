import csv

import pytest

from run_benchmark import scenarios
from src.algorithms.astar import astar
from src.environment.grid import Grid
from src.evaluation.benchmark import benchmark, run_once, save_csv


def test_open_row():
    row = run_once(Grid(5, 5, goal=(0, 4)), astar, "OPTIMISTIC")
    assert row["success"]
    assert row["distance"] == 4
    assert row["unique_visited_cells"] == 5
    assert row["discovery_percentage"] == 40
    assert row["simulation_time_ms"] >= row["planning_time_ms"] >= 0


def test_identical_map_per_policy():
    grid = Grid(5, 5, goal=(0, 4))
    grid.set_obstacle((0, 2))
    rows = benchmark([("demo", None, grid)], [astar])
    assert len(rows) == 3
    assert len({x["policy"] for x in rows}) == 3
    assert all(x["success"] and x["obstacles"] == 1 for x in rows)
    assert grid.is_obstacle((0, 2))


def test_budget_is_separate_from_unreachable():
    row = run_once(Grid(12, 12), astar, "OPTIMISTIC", max_steps=1)
    assert row["status"] == "BUDGET_EXHAUSTED"
    assert row["distance"] == 1


def test_sealed_goal():
    rows = benchmark([list(scenarios())[-1]], [astar])
    assert all(x["status"] == "UNREACHABLE" for x in rows)


def test_ten_repeatable_scenarios():
    def layout():
        return [(name, seed, grid.rows, grid.cols, grid.start, grid.goal,
                 [grid.get_cell((r, c)) for r in range(grid.rows)
                  for c in range(grid.cols)]) for name, seed, grid in scenarios()]
    first = layout()
    assert len(first) == len({x[0] for x in first}) == 10
    assert first == layout()


def test_save_csv(tmp_path):
    rows = benchmark([("tiny", 42, Grid(3, 3))], [astar])
    path = save_csv(rows, tmp_path / "results" / "test.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        saved = list(csv.DictReader(file))
    assert len(saved) == 3
    assert saved[0]["map_id"] == "tiny"
    with pytest.raises(FileExistsError):
        save_csv(rows, path)
