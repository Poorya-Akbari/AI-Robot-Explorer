
from src.config import Config
from src.environment.map_generator import MapGenerator


def get_obstacles(grid):
    """Return all obstacle positions in the grid."""

    return [
        (row, col)
        for row in range(grid.rows)
        for col in range(grid.cols)
        if grid.is_obstacle((row, col))
    ]


def test_map_dimensions():
    config = Config(
        GRID_ROWS=10,
        GRID_COLS=15,
    )

    grid = MapGenerator(config).generate()

    assert grid.rows == 10
    assert grid.cols == 15

    print("Map dimensions: PASS")


def test_start_and_goal_are_free():
    grid = MapGenerator().generate()

    assert not grid.is_obstacle(grid.start)
    assert not grid.is_obstacle(grid.goal)

    print("Start and goal: PASS")


def test_obstacle_density():
    config = Config(
        GRID_ROWS=20,
        GRID_COLS=20,
        OBSTACLE_DENSITY=0.20,
        MIN_OBSTACLE_DISTANCE=0,
    )

    grid = MapGenerator(config).generate()

    obstacles = get_obstacles(grid)

    expected_count = int(400 * 0.20)

    assert len(obstacles) == expected_count

    print("Obstacle density: PASS")


def test_reproducibility():
    config = Config(RANDOM_SEED=42)

    grid1 = MapGenerator(config).generate()
    grid2 = MapGenerator(config).generate()

    obstacles1 = get_obstacles(grid1)
    obstacles2 = get_obstacles(grid2)

    assert obstacles1 == obstacles2

    print("Reproducibility: PASS")


def test_minimum_obstacle_distance():
    config = Config(
        GRID_ROWS=20,
        GRID_COLS=20,
        OBSTACLE_DENSITY=0.20,
        MIN_OBSTACLE_DISTANCE=1,
    )

    grid = MapGenerator(config).generate()

    obstacles = get_obstacles(grid)

    for i, first in enumerate(obstacles):
        for second in obstacles[i + 1:]:
            distance = (
                abs(first[0] - second[0])
                + abs(first[1] - second[1])
            )

            assert distance > 1

    print("Minimum obstacle distance: PASS")


if __name__ == "__main__":
    test_map_dimensions()
    test_start_and_goal_are_free()
    test_obstacle_density()
    test_reproducibility()
    test_minimum_obstacle_distance()

    print("\nAll MapGenerator tests passed!")
