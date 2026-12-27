
from src.environment.grid import Grid


def test_default_grid():
    grid = Grid()

    assert grid.rows == 20
    assert grid.cols == 20
    assert grid.start == (0, 0)
    assert grid.goal == (19, 19)

    print("Default grid: PASS")


def test_valid_positions():
    grid = Grid(rows=5, cols=5)

    assert grid.is_valid_position((0, 0))
    assert grid.is_valid_position((4, 4))
    assert not grid.is_valid_position((-1, 0))
    assert not grid.is_valid_position((5, 5))

    print("Valid positions: PASS")


def test_obstacles():
    grid = Grid(rows=5, cols=5)

    grid.set_obstacle((2, 2))

    assert grid.is_obstacle((2, 2))
    assert not grid.is_obstacle((1, 1))
    assert grid.is_obstacle((-1, 0))

    grid.remove_obstacle((2, 2))

    assert not grid.is_obstacle((2, 2))

    print("Obstacles: PASS")


def test_neighbors():
    grid = Grid(rows=5, cols=5)

    neighbors = grid.get_neighbors((0, 0))

    assert set(neighbors) == {(1, 0), (0, 1)}

    grid.set_obstacle((1, 0))

    neighbors = grid.get_neighbors((0, 0))

    assert (1, 0) not in neighbors
    assert (0, 1) in neighbors

    print("Neighbors: PASS")


def test_reset():
    grid = Grid(rows=5, cols=5)

    grid.set_obstacle((2, 2))
    grid.reset()

    assert not grid.is_obstacle((2, 2))

    print("Reset: PASS")


if __name__ == "__main__":
    test_default_grid()
    test_valid_positions()
    test_obstacles()
    test_neighbors()
    test_reset()

    print("\nAll Grid tests passed!")
