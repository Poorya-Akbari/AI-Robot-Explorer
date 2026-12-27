
from src.algorithms.bfs import BFS
from src.config import FREE, UNKNOWN, OBSTACLE


def test_basic_path():
    grid = [
        [FREE, FREE, FREE],
        [OBSTACLE, OBSTACLE, FREE],
        [FREE, FREE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (2, 2))

    assert result["found"] is True
    assert result["path"][0] == (0, 0)
    assert result["path"][-1] == (2, 2)
    assert len(result["path"]) == 5


def test_unknown_cells():
    grid = [
        [FREE, UNKNOWN],
        [OBSTACLE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (1, 1))

    assert result["found"] is True


def test_unreachable_goal():
    grid = [
        [FREE, OBSTACLE],
        [OBSTACLE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (1, 1))

    assert result["found"] is False
    assert result["path"] == []


def test_start_equals_goal():
    grid = [
        [FREE, FREE],
        [FREE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (0, 0))

    assert result["found"] is True
    assert result["path"] == [(0, 0)]


def test_shortest_path():
    grid = [
        [FREE, FREE, FREE, FREE],
        [FREE, OBSTACLE, OBSTACLE, FREE],
        [FREE, FREE, FREE, FREE],
        [OBSTACLE, OBSTACLE, FREE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (3, 3))

    assert result["found"] is True

    # Manhattan distance is 6, so the shortest path
    # must contain exactly 7 positions.
    assert len(result["path"]) == 7


def test_path_does_not_cross_obstacles():
    grid = [
        [FREE, OBSTACLE, FREE],
        [FREE, FREE, FREE],
        [OBSTACLE, FREE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (2, 2))

    assert result["found"] is True

    for row, col in result["path"]:
        assert grid[row][col] != OBSTACLE


def test_result_metrics():
    grid = [
        [FREE, FREE, FREE],
        [FREE, OBSTACLE, FREE],
        [FREE, FREE, FREE],
    ]

    result = BFS().search(grid, (0, 0), (2, 2))

    assert isinstance(result["expanded_nodes"], int)
    assert result["expanded_nodes"] > 0

    assert isinstance(result["execution_time"], float)
    assert result["execution_time"] >= 0



if __name__ == "__main__":
    test_basic_path()
    test_unknown_cells()
    test_unreachable_goal()
    test_start_equals_goal()

    test_shortest_path()
    test_path_does_not_cross_obstacles()
    test_result_metrics()

    print("All BFS tests passed!")