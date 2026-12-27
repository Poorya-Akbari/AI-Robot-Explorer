import pytest

from src.config import FREE, OBSTACLE, UNKNOWN
from src.environment.grid import Grid
from src.simulation import ExplorationPolicy, Simulation, SimulationStatus


def run(sim):
    sim.start()
    for _ in range(sim.max_steps + 1):
        if sim.is_finished():
            break
        sim.step()
    assert sim.is_finished()


@pytest.mark.parametrize("policy", list(ExplorationPolicy))
def test_hidden_obstacle(policy):
    grid = Grid(5, 5, goal=(0, 4))
    grid.set_obstacle((0, 2))
    sim = Simulation(grid, max_steps=50, policy=policy)
    run(sim)
    assert sim.status == SimulationStatus.SUCCESS
    assert (0, 2) not in sim.robot.traveled_path
    if policy == ExplorationPolicy.OPTIMISTIC:
        assert sim.robot.distance == 6
        assert sim.planner.replanning_count == 1
    else:
        assert sim.frontier_selections > 0
        assert sim.planner.replanning_count == 0


@pytest.mark.parametrize("policy", list(ExplorationPolicy))
def test_sealed_goal(policy):
    grid = Grid(4, 4)
    grid.set_obstacle((2, 3))
    grid.set_obstacle((3, 2))
    sim = Simulation(grid, max_steps=100, policy=policy)
    run(sim)
    assert sim.status == SimulationStatus.UNREACHABLE


def test_policies_choose_different_first_moves():
    grid = Grid(3, 5, start=(1, 2), goal=(1, 4))
    nearest = Simulation(grid, policy="NEAREST_FRONTIER")
    smart = Simulation(grid, policy="SMART_FRONTIER")
    for sim in (nearest, smart):
        sim.start()
        sim.step()
    assert nearest.robot.position == (0, 2)
    assert smart.robot.position == (1, 3)


def test_frontier_route_uses_only_free_cells():
    sim = Simulation(Grid(3, 3, goal=(0, 2)), policy="NEAREST_FRONTIER")
    sim.robot.known_map[1] = [FREE, FREE, FREE]
    sim.robot.known_map[0][2] = FREE
    assert sim.planner.plan(sim.robot, known_only=True)
    assert sim.robot.planned_path == [(1, 0), (1, 1), (1, 2), (0, 2)]
    assert sim.robot.known_map[0][1] == UNKNOWN


def test_reset_keeps_map_and_policy():
    grid = Grid(5, 5)
    grid.set_obstacle((2, 2))
    sim = Simulation(grid, policy="SMART_FRONTIER")
    sim.start()
    sim.step()
    assert sim.frontier_selections == 1
    sim.reset()
    assert sim.frontier_selections == 0
    assert sim.current_target is None
    assert sim.policy == ExplorationPolicy.SMART_FRONTIER
    assert grid.get_cell((2, 2)) == OBSTACLE


def test_frontier_budget():
    sim = Simulation(Grid(4, 4), max_steps=1, policy="NEAREST_FRONTIER")
    run(sim)
    assert sim.status == SimulationStatus.BUDGET_EXHAUSTED
    assert sim.robot.distance == 1
