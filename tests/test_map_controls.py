import pygame
import pytest
from main import create_app
from src.environment.scenario_manager import ScenarioManager
from src.simulation import SimulationStatus, ExplorationPolicy


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    app = create_app(["--scenario", "hard", "--seed", "42", "--algorithm", "astar"])
    yield app
    app.renderer.close()


def click(app, button):
    app.handle_event(pygame.event.Event(
        pygame.MOUSEBUTTONDOWN, button=1, pos=button.rect.center
    ))
    app.draw()


def test_new_map(app):
    app.panel.speed = 3
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3))
    click(app, app.panel.step_button)
    click(app, app.panel.new_map)
    sim = app.run.simulation
    assert app.seed == 43
    assert sim.grid.grid == ScenarioManager.create("hard", seed=43).grid
    assert sim.status == SimulationStatus.READY
    assert sim.robot.distance == 0
    assert app.run.algorithm_name == "A*"
    assert sim.policy == ExplorationPolicy.SMART_FRONTIER
    assert app.panel.speed == 3


def test_switch_map(app):
    click(app, app.panel.next_map)
    assert app.scenario == "open"
    assert app.renderer.rows == 12
    assert app.panel.map_seed is None
    click(app, app.panel.prev_map)
    assert app.scenario == "hard"
    assert app.seed == 42
    assert app.renderer.rows == 20
