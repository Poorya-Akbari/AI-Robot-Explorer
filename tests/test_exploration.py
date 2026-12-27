from src.robot.exploration import Explorer
from src.config import FREE, UNKNOWN, OBSTACLE
import pytest

def test_count_unknown_neighbors():

    explorer = Explorer()

    grid = [
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [FREE, FREE, UNKNOWN],
        [UNKNOWN, OBSTACLE, UNKNOWN]
    ]

    result = explorer.count_unknown_neighbors(
        grid,
        (1, 1)
    )

    assert result == 2

def test_corner_unknown_neighbors():

    explorer = Explorer()

    grid = [
        [FREE, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN]
    ]

    result = explorer.count_unknown_neighbors(
        grid,
        (0, 0)
    )

    assert result == 2

def test_is_frontier():

    explorer = Explorer()

    grid = [
        [FREE, FREE, UNKNOWN],
        [FREE, FREE, UNKNOWN],
        [FREE, FREE, UNKNOWN]
    ]

    assert explorer.is_frontier(
        grid, (1, 1)
    ) is True

def test_not_frontier():

    explorer = Explorer()

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    assert explorer.is_frontier(
        grid, (1, 1)
    ) is False

def test_obstacle_not_frontier():

    explorer = Explorer()

    grid = [
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, OBSTACLE, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN]
    ]

    assert explorer.is_frontier(
        grid, (1, 1)
    ) is False

def test_unknown_not_frontier():

    explorer = Explorer()

    grid = [
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN]
    ]

    assert explorer.is_frontier(
        grid, (1, 1)
    ) is False

def test_find_frontiers():

    explorer = Explorer()

    grid = [
        [FREE, FREE, UNKNOWN],
        [FREE, FREE, UNKNOWN],
        [UNKNOWN, UNKNOWN, UNKNOWN]
    ]

    result = explorer.find_frontiers(grid)

    print("Frontiers:", result)

    assert set(result) == {
        (0, 1),
        (1, 0),
        (1, 1)
    }

def test_fully_explored_map():

    explorer = Explorer()

    grid = [
        [FREE, FREE, FREE],
        [FREE, OBSTACLE, FREE],
        [FREE, FREE, FREE]
    ]

    result = explorer.find_frontiers(grid)

    assert result == []


def test_calculate_distances():

    explorer = Explorer()

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    distances = explorer.calculate_distances(
        grid,
        (0, 0)
    )

    assert distances[(0, 0)] == 0
    assert distances[(0, 1)] == 1
    assert distances[(1, 1)] == 2
    assert distances[(2, 2)] == 4

    assert len(distances) == 9

def test_distances_with_obstacle():

    explorer = Explorer()

    grid = [
        [FREE, OBSTACLE, FREE],
        [FREE, OBSTACLE, FREE],
        [FREE, FREE, FREE]
    ]

    distances = explorer.calculate_distances(
        grid,
        (0, 0)
    )

    assert distances[(0, 2)] == 6

    assert (0, 1) not in distances

    assert (1, 1) not in distances

def test_distances_unknown_cells():

    explorer = Explorer()

    grid = [
        [FREE, UNKNOWN, FREE],
        [FREE, UNKNOWN, FREE],
        [FREE, UNKNOWN, FREE]
    ]

    distances = explorer.calculate_distances(
        grid,
        (0, 0)
    )

    assert (0, 2) not in distances

    assert (1, 2) not in distances

    assert len(distances) == 3

def test_nearest_frontier():

    explorer = Explorer()

    grid = [
        [FREE, OBSTACLE, FREE, UNKNOWN],
        [FREE, OBSTACLE, FREE, OBSTACLE],
        [FREE, FREE, FREE, OBSTACLE],
        [FREE, OBSTACLE, OBSTACLE, OBSTACLE],
        [UNKNOWN, OBSTACLE, OBSTACLE, OBSTACLE]
    ]

    result = explorer.select_nearest_frontier(
        grid,
        (0, 0)
    )

    print("Nearest Frontier:", result)

    assert result == (3, 0)

def test_unreachable_frontier():

    explorer = Explorer()

    grid = [
        [FREE, OBSTACLE, FREE, UNKNOWN],
        [FREE, OBSTACLE, FREE, UNKNOWN],
        [FREE, OBSTACLE, FREE, UNKNOWN]
    ]

    result = explorer.select_nearest_frontier(
        grid,
        (0, 0)
    )

    assert result is None

def test_no_frontier_available():

    explorer = Explorer()

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    result = explorer.select_nearest_frontier(
        grid,
        (1, 1)
    )

    assert result is None

def test_calculate_score():

    explorer = Explorer()

    score = explorer.calculate_score(
        robot_distance=4,
        goal_distance=7,
        unknown_count=3
    )

    assert score == 5.0

def test_custom_weights():

    explorer = Explorer(
        alpha=2,
        beta=3,
        gamma=1
    )

    score = explorer.calculate_score(
        robot_distance=2,
        goal_distance=4,
        unknown_count=3
    )

    assert score == 13.0

def test_information_gain():

    explorer = Explorer()

    score1 = explorer.calculate_score(3, 5, 1)

    score2 = explorer.calculate_score(3, 5, 3)

    assert score2 < score1

def test_smart_vs_nearest():

    explorer = Explorer()

    grid = [
        [UNKNOWN, OBSTACLE, OBSTACLE, OBSTACLE, OBSTACLE],
        [FREE, FREE, FREE, FREE, UNKNOWN],
        [OBSTACLE, OBSTACLE, OBSTACLE, OBSTACLE, UNKNOWN]
    ]

    position = (1, 1)

    goal = (1, 4)

    nearest = explorer.select_nearest_frontier(
        grid,
        position
    )

    smart = explorer.select_best_frontier(
        grid,
        position,
        goal
    )

    print("Nearest Frontier:", nearest)

    print("Smart Frontier:", smart)

    assert nearest == (1, 0)

    assert smart == (1, 3)


def test_smart_no_frontier():

    explorer = Explorer()

    grid = [
        [FREE, FREE, FREE],
        [FREE, FREE, FREE],
        [FREE, FREE, FREE]
    ]

    result = explorer.select_best_frontier(
        grid,
        (0, 0),
        (2, 2)
    )

    assert result is None

def test_smart_unreachable_frontier():

    explorer = Explorer()

    grid = [
        [FREE, OBSTACLE, FREE, UNKNOWN],
        [FREE, OBSTACLE, FREE, UNKNOWN],
        [FREE, OBSTACLE, FREE, UNKNOWN]
    ]

    result = explorer.select_best_frontier(
        grid,
        (0, 0),
        (2, 3)
    )

    assert result is None

def test_invalid_weights():

    with pytest.raises(ValueError):

        Explorer(
            alpha=-1,
            beta=1,
            gamma=2
        )

    