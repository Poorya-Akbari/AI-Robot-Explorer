import pytest

from main import create_app
from src.algorithms.astar import astar
from src.environment.scenario_manager import ScenarioManager
from src.simulation import SimulationStatus
from src.ui.run_selector import bfs

@pytest.fixture(autouse=True)
def headless(monkeypatch):

    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")

def test_defaults():

    app = create_app([])

    try:

        sim = app.run.simulation

        assert sim.planner.algorithm is bfs

        assert sim.status == SimulationStatus.READY

    finally:

        app.renderer.close()

def test_hard_astar():

    app = create_app([
        "--scenario", "hard",
        "--seed", "71",
        "--algorithm", "astar"
    ])

    try:

        sim = app.run.simulation

        expected = ScenarioManager.create(
            "hard",
            seed=71
        )

        assert sim.grid.grid == expected.grid

        assert sim.planner.algorithm is astar

        assert app.panel.algorithm == "A*"

    finally:

        app.renderer.close()

@pytest.mark.parametrize(
    "name, algorithm, expected",
    [
        (
            "zigzag",
            "astar",
            SimulationStatus.SUCCESS
        ),
        (
            "sealed",
            "bfs",
            SimulationStatus.UNREACHABLE
        )
    ]
)
def test_scenario_result(name, algorithm, expected):

    app = create_app([
        "--scenario", name,
        "--algorithm", algorithm
    ])

    try:

        sim = app.run.simulation

        assert sim.grid.grid == ScenarioManager.create(name).grid

        sim.start()

        for _ in range(sim.max_steps):

            sim.step()

            if sim.is_finished():
                break

        assert sim.status == expected

    finally:

        app.renderer.close()

@pytest.mark.parametrize(
    "flag, value",
    [
        ("--scenario", "invalid"),
        ("--algorithm", "invalid"),
        ("--seed", "abc")
    ]
)
def test_invalid_input(flag, value, capsys):

    with pytest.raises(SystemExit) as error:

        create_app([flag, value])

    assert error.value.code == 2

    assert flag in capsys.readouterr().err

def test_help(capsys):

    with pytest.raises(SystemExit) as result:

        create_app(["--help"])

    assert result.value.code == 0

    output = capsys.readouterr().out

    for flag in (
        "--scenario",
        "--algorithm",
        "--seed"
    ):

        assert flag in output