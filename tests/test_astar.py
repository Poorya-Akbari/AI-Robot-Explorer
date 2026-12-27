from src.algorithms.astar import get_neighbors, reconstruct_path

from src.config import FREE, UNKNOWN, OBSTACLE

from src.algorithms.astar import (
    get_neighbors,
    reconstruct_path,
    astar
)

from src.config import FREE, UNKNOWN, OBSTACLE
def test_neighbors_center():

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    result = get_neighbors(grid, (1, 1))

    assert len(result) == 4

    assert set(result) == {
        (0, 1),
        (2, 1),
        (1, 0),
        (1, 2)
    }


def test_neighbors_corner():

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    result = get_neighbors(grid, (0, 0))

    assert set(result) == {
        (1, 0),
        (0, 1)
    }


def test_neighbors_obstacles():

    grid = [
        [FREE, OBSTACLE, FREE],
        [FREE, FREE, OBSTACLE],
        [FREE, FREE, FREE]
    ]

    result = get_neighbors(grid, (1, 1))

    assert set(result) == {
        (1, 0),
        (2, 1)
    }


def test_neighbors_unknown():

    grid = [
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, FREE, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN]
    ]

    result = get_neighbors(grid, (1, 1))

    assert len(result) == 4


def test_neighbors_blocked():

    grid = [
        [FREE, OBSTACLE, FREE],
        [OBSTACLE, FREE, OBSTACLE],
        [FREE, OBSTACLE, FREE]
    ]

    result = get_neighbors(grid, (1, 1))

    assert result == []
def test_reconstruct_path():

    came_from = {
        (0, 1): (0, 0),
        (0, 2): (0, 1),
        (1, 2): (0, 2),
        (2, 2): (1, 2)
    }

    result = reconstruct_path(
        came_from,
        (0, 0),
        (2, 2)
    )

    expected = [
        (0, 0),
        (0, 1),
        (0, 2),
        (1, 2),
        (2, 2)
    ]

    assert result == expected
def test_reconstruct_same_position():

    result = reconstruct_path(
        {},
        (2, 2),
        (2, 2)
    )

    assert result == [(2, 2)]
def test_reconstruct_missing_parent():

    came_from = {
        (2, 2): (1, 2)
    }

    result = reconstruct_path(
        came_from,
        (0, 0),
        (2, 2)
    )

    assert result == []
def test_reconstruct_cycle():

    came_from = {
        (1, 1): (1, 2),
        (1, 2): (1, 1)
    }

    result = reconstruct_path(
        came_from,
        (0, 0),
        (1, 1)
    )

    assert result == []

def test_astar_empty_grid():

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    result = astar(grid, (0, 0), (2, 2))

    assert result["found"] is True

    assert result["cost"] == 4

    assert len(result["path"]) == 5

    assert result["path"][0] == (0, 0)

    assert result["path"][-1] == (2, 2)

    assert result["expanded_nodes"] > 0

    assert result["execution_time"] >= 0

def test_astar_with_obstacles():

    grid = [
        [FREE, OBSTACLE, FREE],
        [FREE, OBSTACLE, FREE],
        [FREE, FREE, FREE]
    ]

    result = astar(grid, (0, 0), (0, 2))

    assert result["found"] is True

    assert result["cost"] == 6

    assert result["path"] == [
        (0, 0),
        (1, 0),
        (2, 0),
        (2, 1),
        (2, 2),
        (1, 2),
        (0, 2)
    ]

def test_astar_no_path():

    grid = [
        [FREE, OBSTACLE, FREE],
        [OBSTACLE, OBSTACLE, FREE],
        [FREE, FREE, FREE]
    ]

    result = astar(grid, (0, 0), (2, 2))

    assert result["found"] is False

    assert result["path"] == []

    assert result["cost"] == float("inf")

def test_astar_unknown_grid():

    grid = [
        [FREE, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN]
    ]

    result = astar(grid, (0, 0), (2, 2))

    assert result["found"] is True

    assert result["cost"] == 4

def test_astar_same_position():

    grid = [
        [FREE, FREE],
        [FREE, FREE]
    ]

    result = astar(grid, (0, 0), (0, 0))

    assert result["found"] is True

    assert result["cost"] == 0

    assert result["path"] == [(0, 0)]

    assert result["expanded_nodes"] == 0

def test_astar_custom_move_cost():

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    result = astar(
        grid,
        (0, 0),
        (2, 2),
        move_cost=2
    )

    assert result["found"] is True

    assert result["cost"] == 8

