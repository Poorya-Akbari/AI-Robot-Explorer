import csv

import pygame as pg
import pytest

import main
from src.simulation import SimulationStatus


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    instance = main.create_app(["--scenario", "open"])
    instance.log_dir = tmp_path / "gui"
    yield instance
    instance.renderer.close()


def click(app, button):
    app.handle_event(pg.event.Event(
        pg.MOUSEBUTTONDOWN, button=1, pos=button.rect.center
    ))


def rows(app):
    records = []
    for path in app.log_dir.glob("*.csv"):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            records.extend(csv.DictReader(stream))
    return records


@pytest.mark.parametrize("name,status", [
    ("open", "SUCCESS"), ("sealed", "UNREACHABLE"),
    ("07_random", "SUCCESS"),
])
def test_finish_once(app, name, status):
    app.change_map(name, 42)
    click(app, app.panel.start_button)
    app.advance(2000)
    app.advance(2000)
    app.draw()
    click(app, app.panel.step_button)
    click(app, app.panel.reset_button)
    app.end_session(app.run.simulation, "exit")
    row, = rows(app)
    assert row["status"] == status
    assert row["success"] == str(status == "SUCCESS")
    assert row["scenario"] == name
    assert row["algorithm"] == "BFS"
    assert row["policy"] == "OPTIMISTIC"
    assert row["seed"] == ("101" if name == "07_random" else "")
    assert row["end_reason"] == "finished"
    assert float(row["step_time_ms"]) >= float(row["planning_time_ms"]) >= 0
    if name == "07_random":
        assert int(row["distance"]) == 30


def test_manual_step_reset_and_second_run(app):
    app.run.simulation.max_steps = 1
    for _ in range(2):
        click(app, app.panel.step_button)
        click(app, app.panel.reset_button)
    records = rows(app)
    assert len(records) == 2
    assert all(r["status"] == "BUDGET_EXHAUSTED" and r["distance"] == "1"
               for r in records)


def test_pausing_does_not_end_run(app, monkeypatch):
    ticks = iter([1.0, 1.125, 99.0, 99.25])
    monkeypatch.setattr(main, "perf_counter", lambda: next(ticks))
    app.run.simulation.max_steps = 2
    click(app, app.panel.start_button)
    app.advance(1)
    click(app, app.panel.pause_button)
    app.advance(500)
    assert not rows(app)
    click(app, app.panel.step_button)
    row, = rows(app)
    assert float(row["step_time_ms"]) == 375


@pytest.mark.parametrize("reason", ["reset", "exit", "method_changed", "map_changed"])
def test_interrupted(app, reason):
    app.change_map("easy", 71)
    app.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_a))
    app.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_3))
    assert not rows(app)
    click(app, app.panel.step_button)
    if reason == "method_changed":
        app.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_b))
    elif reason == "map_changed":
        click(app, app.panel.new_map)
    elif reason == "reset":
        click(app, app.panel.reset_button)
    else:
        app.end_session(app.run.simulation, "exit")
    row, = rows(app)
    assert row["status"] == "INTERRUPTED" and row["success"] == ""
    assert row["scenario"] == "easy" and row["seed"] == "71"
    assert row["obstacles"] == "40"
    assert row["algorithm"] == "ASTAR" and row["policy"] == "SMART_FRONTIER"
    assert row["end_reason"] == reason
    assert app.step_ms == 0


def test_unwritable_directory_is_reported(app, capsys):
    app.log_dir.touch()
    app.run.simulation.max_steps = 1
    click(app, app.panel.step_button)
    assert app.run.simulation.status == SimulationStatus.BUDGET_EXHAUSTED
    assert "Could not save simulation result" in capsys.readouterr().err
