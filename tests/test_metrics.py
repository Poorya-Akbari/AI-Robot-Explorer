import pytest

from src.config import FREE, UNKNOWN, OBSTACLE

from src.environment.grid import Grid

from src.simulation import Simulation

from src.evaluation.metrics import Metrics


def test_discovery_percentage():

    grid = [
        [FREE, FREE],
        [OBSTACLE, UNKNOWN]
    ]

    result = Metrics.calculate_discovery(grid)

    assert result == 75.0


def test_unknown_map():

    grid = [
        [UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN]
    ]

    result = Metrics.calculate_discovery(grid)

    assert result == 0.0


def test_fully_discovered_map():

    grid = [
        [FREE, FREE],
        [FREE, OBSTACLE]
    ]

    result = Metrics.calculate_discovery(grid)

    assert result == 100.0


def test_empty_map():

    assert Metrics.calculate_discovery([]) == 0.0


def test_unique_cells():

    path = [
        (0, 0),
        (0, 1),
        (0, 2),
        (0, 1)
    ]

    result = Metrics.calculate_unique_cells(path)

    assert result == 3


def test_revisited_cells():

    path = [
        (0, 0),
        (0, 1),
        (0, 2),
        (0, 1),
        (0, 0)
    ]

    result = Metrics.calculate_revisited_cells(path)

    assert result == 2


def test_success_summary():

    grid = Grid(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(0, 4)
    )

    sim = Simulation(grid)

    sim.start()

    for _ in range(10):

        if sim.is_finished():
            break

        sim.step()

    result = Metrics.get_summary(sim)

    print(result)

    assert result["success"] is True

    assert result["distance"] == 4

    assert result["total_cost"] == 4

    assert result["unique_visited_cells"] == 5

    assert result["revisited_cells"] == 0

    assert result["planning_time_ms"] >= 0


def test_failed_summary():

    grid = Grid(rows=5, cols=5)

    grid.set_obstacle((0, 1))
    grid.set_obstacle((1, 0))

    sim = Simulation(grid)

    sim.start()

    sim.step()

    result = Metrics.get_summary(sim)

    assert result["success"] is False

    assert result["status"] == "UNREACHABLE"

    assert result["distance"] == 0