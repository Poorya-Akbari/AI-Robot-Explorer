import pytest

from src.robot.robot import Robot
from src.robot.replanning import Replanner
from src.config import OBSTACLE
from src.environment.grid import Grid
from src.robot.sensor import Sensor


@pytest.fixture
def scene():

    robot = Robot((0, 0), (4, 4), 5, 5)

    planner = Replanner()

    return robot, planner


def test_empty_path(scene):

    robot, planner = scene

    assert planner.is_path_valid(robot) is False


def test_valid_path(scene):

    robot, planner = scene

    robot.planned_path = [
        (0, 1),
        (0, 2),
        (0, 3)
    ]

    assert planner.is_path_valid(robot) is True


def test_blocked_path(scene):

    robot, planner = scene

    robot.planned_path = [
        (0, 1),
        (0, 2),
        (0, 3)
    ]

    robot.known_map[0][2] = OBSTACLE

    assert planner.is_path_valid(robot) is False


def test_obstacle_outside_path(scene):

    robot, planner = scene

    robot.planned_path = [
        (0, 1),
        (0, 2),
        (0, 3)
    ]

    robot.known_map[1][0] = OBSTACLE

    assert planner.is_path_valid(robot) is True


def test_invalid_position(scene):

    robot, planner = scene

    robot.planned_path = [
        (-1, 0)
    ]

    assert planner.is_path_valid(robot) is False


def test_disconnected_path(scene):

    robot, planner = scene

    robot.planned_path = [
        (0, 1),
        (0, 4)
    ]

    assert planner.is_path_valid(robot) is False

def test_initial_plan(scene):

    robot, planner = scene

    result = planner.plan(robot)

    assert result is True

    assert len(robot.planned_path) == 8

    assert robot.planned_path[-1] == robot.goal

    assert robot.position not in robot.planned_path

    assert planner.replanning_count == 0

    assert planner.total_expanded_nodes > 0

    assert planner.total_execution_time >= 0

def test_replan_after_obstacle():

    grid = Grid(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(0, 4)
    )

    grid.set_obstacle((0, 2))

    robot = Robot(
        grid.start,
        grid.goal,
        grid.rows,
        grid.cols
    )

    sensor = Sensor()

    planner = Replanner()

    # Initial scan
    sensor.scan(robot, grid)

    # Initial planning
    result = planner.plan(robot)

    assert result is True

    print("Initial Path:", robot.planned_path)

    assert (0, 2) in robot.planned_path

    # Move one step
    next_position = robot.planned_path[0]

    moved = robot.move(next_position)

    assert moved is True

    robot.planned_path.pop(0)

    # Discover hidden obstacle
    sensor.scan(robot, grid)

    print("Current Position:", robot.position)

    assert robot.known_map[0][2] == OBSTACLE

    assert planner.is_path_valid(robot) is False

    # Replanning
    result = planner.replan(robot)

    assert result is True

    print("New Path:", robot.planned_path)

    print("Replanning Count:", planner.replanning_count)

    print("Expanded Nodes:", planner.total_expanded_nodes)

    assert (0, 2) not in robot.planned_path

    assert planner.replanning_count == 1

    assert planner.is_path_valid(robot) is True

    assert robot.planned_path[-1] == grid.goal

def test_unreachable_goal():

    grid = Grid(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(4, 4)
    )

    grid.set_obstacle((0, 1))
    grid.set_obstacle((1, 0))

    robot = Robot(
        grid.start,
        grid.goal,
        grid.rows,
        grid.cols
    )

    sensor = Sensor()

    planner = Replanner()

    sensor.scan(robot, grid)

    result = planner.plan(robot)

    assert result is False

    assert robot.planned_path == []


def test_temporary_target(scene):

    robot, planner = scene

    result = planner.plan(robot, (2, 2))

    assert result is True

    assert robot.planned_path[-1] == (2, 2)

    assert robot.goal == (4, 4)



def test_replanner_reset(scene):

    robot, planner = scene

    planner.plan(robot)

    planner.replan(robot)

    planner.reset()

    assert planner.replanning_count == 0

    assert planner.total_expanded_nodes == 0

    assert planner.total_execution_time == 0.0