import pytest

from src.config import FREE, OBSTACLE, UNKNOWN
from src.environment.grid import Grid
from src.robot.robot import Robot
from src.robot.sensor import Sensor


@pytest.fixture
def scene():
    """Each test gets its own real Grid, Robot and Sensor."""
    grid = Grid(rows=5, cols=5, start=(2, 2), goal=(4, 4))
    for position in [(0, 3), (1, 1), (1, 3), (2, 1), (3, 2), (3, 3)]:
        grid.set_obstacle(position)
    robot = Robot(grid.start, grid.goal, grid.rows, grid.cols)
    return grid, robot, Sensor()


def test_sensor(scene):
    grid, robot, sensor = scene
    discovered = sensor.scan(robot, grid)
    assert len(discovered) == 4
    assert set(discovered) == {(1, 2), (3, 2), (2, 1), (2, 3)}
    assert robot.known_map[1][2] == FREE
    assert robot.known_map[3][2] == OBSTACLE
    assert robot.known_map[2][1] == OBSTACLE
    assert robot.known_map[2][3] == FREE
    assert robot.known_map[1][1] == UNKNOWN
    assert robot.known_map[0][0] == UNKNOWN


def test_move(scene):
    grid, robot, sensor = scene
    assert robot.move((2, 3)) is False  # Not yet observed
    sensor.scan(robot, grid)
    for position in [(2, 1), (1, 3), (-1, 2), (2, 4), (2, 2)]:
        assert robot.move(position) is False
    assert robot.position == (2, 2)
    assert robot.distance == 0
    assert robot.traveled_path == [(2, 2)]
    assert robot.move((2, 3)) is True
    assert robot.position == (2, 3)
    assert robot.distance == 1
    assert robot.traveled_path == [(2, 2), (2, 3)]


def test_reset(scene):
    grid, robot, sensor = scene
    sensor.scan(robot, grid)
    assert robot.move((2, 3)) is True
    robot.planned_path = [(2, 4), (3, 4)]
    robot.reset()
    assert robot.position == grid.start
    assert robot.distance == 0
    assert robot.goal == grid.goal
    assert robot.traveled_path == [grid.start]
    assert robot.planned_path == []
    assert robot.known_map[2][2] == FREE
    assert robot.known_map[2][3] == UNKNOWN
    assert robot.known_map[2][1] == UNKNOWN
    assert robot.reached_goal() is False
    assert grid.get_cell((2, 1)) == OBSTACLE


def test_corner():
    grid = Grid(rows=3, cols=4)
    grid.set_obstacle((0, 1))
    robot = Robot(grid.start, grid.goal, grid.rows, grid.cols)
    discovered = Sensor().scan(robot, grid)
    assert set(discovered) == {(0, 1), (1, 0)}
    assert robot.known_map[0][1] == OBSTACLE
    assert robot.known_map[1][0] == FREE
    assert robot.known_map[1][1] == UNKNOWN
    assert robot.known_map[-1][0] == UNKNOWN
    assert robot.known_map[0][-1] == UNKNOWN


def test_repeat_scan(scene):
    grid, robot, sensor = scene
    sensor.scan(robot, grid)
    assert sensor.scan(robot, grid) == []


def test_new_cells_after_move(scene):
    grid, robot, sensor = scene
    sensor.scan(robot, grid)
    assert robot.move((2, 3))
    assert robot.move((2, 4)) is False
    discovered = sensor.scan(robot, grid)
    assert set(discovered) == {(1, 3), (3, 3), (2, 4)}
    assert robot.move((2, 4)) is True
    assert robot.distance == 2
