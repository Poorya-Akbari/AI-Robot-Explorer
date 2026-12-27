import pytest

from src.environment.grid import Grid
from src.simulation import Simulation, SimulationStatus

def test_initial_state():

    grid = Grid(rows=5, cols=5)

    sim = Simulation(grid)

    assert sim.status == SimulationStatus.READY

    assert sim.robot.position == grid.start

    assert sim.robot.distance == 0

    assert sim.is_finished() is False

def test_empty_environment():

    grid = Grid(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(4, 4)
    )

    sim = Simulation(grid)

    sim.start()

    for _ in range(10):

        if sim.is_finished():
            break

        sim.step()

    assert sim.status == SimulationStatus.SUCCESS

    assert sim.robot.distance == 8

    assert sim.planner.replanning_count == 0

def test_dynamic_replanning():

    grid = Grid(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(0, 4)
    )

    grid.set_obstacle((0, 2))

    sim = Simulation(grid)

    sim.start()

    for _ in range(20):

        if sim.is_finished():
            break

        sim.step()

    assert sim.status == SimulationStatus.SUCCESS

    assert sim.robot.distance == 6

    assert sim.planner.replanning_count == 1

    assert (0, 2) not in sim.robot.traveled_path

def test_unreachable_environment():

    grid = Grid(rows=5, cols=5)

    grid.set_obstacle((0, 1))
    grid.set_obstacle((1, 0))

    sim = Simulation(grid)

    sim.start()

    sim.step()

    assert sim.status == SimulationStatus.UNREACHABLE

    assert sim.robot.distance == 0

    assert sim.is_finished() is True


def test_budget_exhausted():

    grid = Grid(rows=5, cols=5)

    sim = Simulation(grid, max_steps=3)

    sim.start()

    for _ in range(5):

        sim.step()

    assert sim.status == SimulationStatus.BUDGET_EXHAUSTED

    assert sim.robot.distance == 3

    assert sim.is_finished() is True

def test_pause_resume():

    grid = Grid(rows=5, cols=5)

    sim = Simulation(grid)

    sim.start()

    sim.step()

    position_before_pause = sim.robot.position

    sim.pause()

    assert sim.status == SimulationStatus.PAUSED

    sim.step()

    assert sim.robot.position == position_before_pause

    assert sim.robot.distance == 1

    sim.start()

    sim.step()

    assert sim.status == SimulationStatus.RUNNING

    assert sim.robot.distance == 2

def test_simulation_reset():

    grid = Grid(rows=5, cols=5)

    grid.set_obstacle((0, 2))

    sim = Simulation(grid)

    sim.start()

    sim.step()
    sim.step()

    sim.reset()

    assert sim.status == SimulationStatus.READY

    assert sim.robot.position == grid.start

    assert sim.robot.distance == 0

    assert sim.robot.planned_path == []

    assert sim.robot.traveled_path == [grid.start]

    assert sim.planner.replanning_count == 0

    assert sim.planner.total_expanded_nodes == 0

    assert grid.is_obstacle((0, 2)) is True

def test_success_on_last_step():

    grid = Grid(
        rows=5,
        cols=5,
        start=(0, 0),
        goal=(0, 3)
    )

    sim = Simulation(grid, max_steps=3)

    sim.start()

    for _ in range(3):

        sim.step()

    assert sim.robot.distance == 3

    assert sim.status == SimulationStatus.SUCCESS

def test_invalid_budget():

    grid = Grid(rows=5, cols=5)

    with pytest.raises(ValueError):

        Simulation(grid, max_steps=0)