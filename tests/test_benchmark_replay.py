import pygame
import pytest

from main import create_app
from run_benchmark import scenarios
from src.environment.benchmark_maps import MAP_IDS
from src.evaluation.benchmark import summarize_repeats
from src.simulation import SimulationStatus


@pytest.fixture
def replay(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    app = create_app(["--map-id", "01_open", "--algorithm", "astar", "--policy", "smart"])
    yield app
    app.renderer.close()


def test_replay_all_layouts(replay):
    for name, seed, grid in scenarios():
        actual = replay.run.simulation.grid
        assert replay.scenario == name and replay.seed == seed
        assert (actual.grid, actual.start, actual.goal) == (grid.grid, grid.start, grid.goal)
        assert replay.panel.map_seed is None
        assert replay.run.policy_name == "Smart Frontier"
        replay.draw()
        replay.handle_event(pygame.event.Event(
            pygame.MOUSEBUTTONDOWN, button=1, pos=replay.panel.next_map.rect.center
        ))
    assert replay.scenario == MAP_IDS[0]


@pytest.mark.parametrize("algorithm, moves", [("astar", 42), ("bfs", 30)])
def test_random_07(monkeypatch, algorithm, moves):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    app = create_app(["--map-id", "07_random", "--algorithm", algorithm])
    try:
        sim = app.run.simulation
        sim.start()
        for _ in range(sim.max_steps):
            sim.step()
            if sim.is_finished():
                break
        assert sim.status == SimulationStatus.SUCCESS
        assert sim.robot.distance == moves
    finally:
        app.renderer.close()


@pytest.mark.parametrize("extra", [["--seed", "0"], ["--scenario", "wall"]])
def test_conflicting_inputs(extra):
    with pytest.raises(SystemExit) as exc:
        create_app(["--map-id", "07_random", *extra])
    assert exc.value.code == 2


def samples():
    return [dict(map_id="01_open", algorithm="BFS", policy="OPTIMISTIC",
                 trial=i, distance=22, simulation_time_ms=v, planning_time_ms=v/2)
            for i, v in enumerate([8, 100, 4], 1)]


def test_time_median():
    row, = summarize_repeats(samples(), 3)
    assert row["simulation_time_ms"] == 8
    assert row["planning_time_ms"] == 4
    assert row["repeats"] == 3
    assert "trial" not in row


def test_inconsistent_distance():
    rows = samples()
    rows[1]["distance"] += 1
    with pytest.raises(ValueError, match="distance"):
        summarize_repeats(rows, 3)


def test_missing_trial():
    with pytest.raises(ValueError, match="Missing"):
        summarize_repeats(samples()[:2], 3)


def test_plots_with_repeated_times(tmp_path):
    import pandas as pd
    from src.evaluation.plots import draw, summarize, METRICS

    rows = [dict(map_id="01_open", repeats=5, algorithm=algorithm,
                 policy="OPTIMISTIC", status="SUCCESS", **{k: 1 for k in METRICS})
            for algorithm in ("ASTAR", "BFS")]
    summary, paired = summarize(pd.DataFrame(rows))
    draw(summary, paired, tmp_path)
    assert (tmp_path / "overview.png").is_file()
    assert (tmp_path / "distance_by_map.png").is_file()
