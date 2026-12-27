"""Run with python -m pytest tests/test_run_selector.py -q."""
import pygame as pg
import pytest

from main import App
from src.config import UNKNOWN, OBSTACLE
from src.environment.grid import Grid
from src.simulation import SimulationStatus as Status
from src.ui.run_selector import ALGORITHMS, POLICIES, Run


def make_grid(size=12):
    grid = Grid(size, size, start=(0, 0), goal=(0, size - 1))
    grid.set_obstacle((0, 2))
    return grid


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    was_initialized = pg.get_init()
    pg.init()
    try:
        yield App(make_grid(20))
    finally:
        if not was_initialized:
            pg.quit()
        else:
            pg.display.quit()
            pg.display.init()


def choose(app, key):
    rect = app.panel.choices[key]
    app.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=rect.center))


@pytest.mark.parametrize("algorithm", [pg.K_a, pg.K_b], ids=["astar", "bfs"])
@pytest.mark.parametrize("policy", list(POLICIES), ids=["optimistic", "nearest", "smart"])
def test_six_methods(algorithm, policy):
    run = Run(make_grid())
    run.select(algorithm)
    run.select(policy)
    sim = run.simulation
    assert sim.planner.algorithm is ALGORITHMS[algorithm]
    assert sim.policy == POLICIES[policy]
    sim.start()
    for _ in range(sim.max_steps):
        sim.step()
        if sim.is_finished():
            break
    assert sim.status == Status.SUCCESS
    assert (0, 2) not in sim.robot.traveled_path


def test_change_preserves_map_and_speed(app):
    before = app.run.simulation
    original = before.grid
    app.panel.speed = 3
    before.start()
    before.step()
    before.step()
    app.accumulator = 0.21
    assert before.robot.distance == 2
    assert before.planner.replanning_count == 1
    assert before.robot.known_map[0][2] == OBSTACLE
    choose(app, pg.K_a)
    sim = app.run.simulation
    assert sim is not before and sim.grid is original
    assert sim.grid.get_cell((0, 2)) == OBSTACLE
    assert sim.robot.known_map[0][2] == UNKNOWN
    assert sim.robot.position == original.start and sim.robot.distance == 0
    assert sim.planner.replanning_count == sim.planner.total_expanded_nodes == 0
    assert sim.robot.planned_path == [] and sim.robot.traveled_path == [original.start]
    assert sim.status == Status.READY and app.accumulator == 0
    assert app.panel.speed == 3 and app.panel.algorithm == "A*"
    sim.start()
    sim.step()
    app.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_3))
    selected = app.run.simulation
    assert selected.grid is original and selected.robot.distance == 0
    assert selected.policy is POLICIES[pg.K_3]
    assert selected.planner.algorithm is ALGORITHMS[pg.K_a]
    assert selected.status == Status.READY
    app.draw()


def test_repeat_selection_is_a_noop(app):
    sim = app.run.simulation
    sim.start()
    sim.step()
    choose(app, pg.K_b)
    choose(app, pg.K_1)
    assert app.run.simulation is sim
    assert sim.status == Status.RUNNING and sim.robot.distance == 1


def test_controls_are_visible_and_clickable(app):
    for key in (pg.K_a, pg.K_b, pg.K_3, pg.K_2, pg.K_1):
        choose(app, key)
        app.draw()
        rect = app.panel.choices[key]
        screen = pg.display.get_surface()
        assert screen.get_rect().contains(rect)
        assert rect.top >= app.renderer.height
        color = screen.get_at((rect.right - 6, rect.centery))[:3]
        assert color in (app.panel.ACTIVE, (136, 242, 211))
        assert app.run.algorithm_name in pg.display.get_caption()[0]
        assert app.run.policy_name in pg.display.get_caption()[0]
