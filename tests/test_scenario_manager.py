import pytest

from src.environment.scenario_manager import ScenarioManager
from src.environment.grid import Grid
from src.config import FREE


def test_open_map():

    grid = ScenarioManager.create("open")

    assert isinstance(grid, Grid)

    assert grid.rows == 12
    assert grid.cols == 12

    assert grid.start == (0, 0)
    assert grid.goal == (11, 11)

    for row in range(grid.rows):
        for col in range(grid.cols):
            assert grid.get_cell((row, col)) == FREE


def test_hidden_obstacle():

    grid = ScenarioManager.create("hidden")

    assert grid.start == (0, 0)
    assert grid.goal == (0, 11)

    assert grid.is_obstacle((0, 2)) is True
    assert grid.is_obstacle((0, 1)) is False


def test_sealed_goal():

    grid = ScenarioManager.create("sealed")

    assert grid.is_obstacle((10, 11)) is True
    assert grid.is_obstacle((11, 10)) is True

    assert grid.get_neighbors(grid.goal) == []


def test_invalid_scenario():

    with pytest.raises(ValueError):

        ScenarioManager.create("invalid")


def test_independent_maps():

    grid1 = ScenarioManager.create("open")
    grid2 = ScenarioManager.create("open")

    grid1.set_obstacle((2, 2))

    assert grid2.is_obstacle((2, 2)) is False

@pytest.mark.parametrize(
    "name, count",
    [
        ("easy", 40),
        ("medium", 80),
        ("hard", 120)
    ]
)
def test_density(name, count):

    grid = ScenarioManager.create(
        name,
        seed=42
    )

    assert grid.rows == 20
    assert grid.cols == 20

    obstacle_count = 0

    for row in range(grid.rows):

        for col in range(grid.cols):

            if grid.is_obstacle((row, col)):

                obstacle_count += 1

    assert obstacle_count == count

def test_same_seed():

    grid1 = ScenarioManager.create(
        "hard",
        seed=42
    )

    grid2 = ScenarioManager.create(
        "hard",
        seed=42
    )

    assert grid1.grid == grid2.grid

def test_different_seeds():

    grid1 = ScenarioManager.create(
        "medium",
        seed=42
    )

    grid2 = ScenarioManager.create(
        "medium",
        seed=71
    )

    assert grid1.grid != grid2.grid

def test_different_seeds():

    grid1 = ScenarioManager.create(
        "medium",
        seed=42
    )

    grid2 = ScenarioManager.create(
        "medium",
        seed=71
    )

    assert grid1.grid != grid2.grid

def test_wall():

    grid = ScenarioManager.create("wall")

    for row in range(13):

        assert grid.is_obstacle((row, 7))

    assert not grid.is_obstacle((13, 7))
    assert not grid.is_obstacle((14, 7))

def test_zigzag():

    grid = ScenarioManager.create("zigzag")

    walls = [
        (4, 17),
        (9, 2),
        (14, 17)
    ]

    for col, gap in walls:

        for row in range(20):

            if row == gap:

                assert not grid.is_obstacle((row, col))

            else:

                assert grid.is_obstacle((row, col))

