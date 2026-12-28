"""AI Robot Explorer. Switch with B/A and 1/2/3 or click the selector."""
import argparse
import sys
from pathlib import Path
from time import perf_counter

from dataclasses import replace
from math import ceil

from src.config import DEFAULT_CONFIG
from src.environment.scenario_loader import load_scenario
from src.environment.scenario_manager import ScenarioManager
import pygame

from src.environment.benchmark_maps import MAP_IDS, load_map
from src.environment.map_generator import MapGenerator
from src.evaluation.gui_log import save_gui_run
from src.simulation import SimulationStatus
from src.ui.renderer import Renderer
from src.ui.run_selector import Run, SelectionPanel


SCENARIOS = ("default", *ScenarioManager.DENSITIES, "open", "hidden",
             "wall", "zigzag", "sealed")


def build_grid(name, seed):
    if name == "default":
        config = replace(DEFAULT_CONFIG, RANDOM_SEED=seed)
        return MapGenerator(config).generate()
    return ScenarioManager.create(name, seed=seed)


class App:
    def __init__(self, grid, scenario="default", seed=DEFAULT_CONFIG.RANDOM_SEED):
        self.scenario = scenario
        self.seed = seed
        self.log_dir = None  # Enabled by the GUI entry point only.
        self.step_ms = 0.0
        self.run = Run(grid)
        self.setup_view(grid)

    def setup_view(self, grid):
        self.renderer = Renderer(
            rows=grid.rows, cols=grid.cols, panel_width=360,
            cell_size=max(25, ceil(500 / grid.rows)),
        )
        self.panel = SelectionPanel(self.renderer, self.run)
        if self.scenario in MAP_IDS:
            self.panel.map_label = "Map " + self.scenario[:2]
        else:
            self.panel.map_label = self.scenario.title()
        if self.scenario == "default" or self.scenario in ScenarioManager.DENSITIES:
            self.panel.map_seed = self.seed
        self.accumulator = 0.0

    def _record(self, sim, reason):
        if self.log_dir is None:
            return
        seeded = self.scenario in MAP_IDS or self.panel.map_seed is not None
        try:
            path = save_gui_run(
                self.log_dir, sim, self.scenario, self.seed if seeded else None,
                self.step_ms, reason,
            )
        except OSError as exc:
            print(f"Could not save simulation result: {exc}", file=sys.stderr)
        else:
            print(f"Saved simulation result: {path}")

    def end_session(self, sim, reason):
        # Finished runs were saved on their last step. READY never started.
        if sim.status in (SimulationStatus.RUNNING, SimulationStatus.PAUSED):
            self._record(sim, reason)
        self.step_ms = 0.0

    def _step(self, sim):
        if sim.status != SimulationStatus.RUNNING:
            return
        start = perf_counter()
        sim.step()
        self.step_ms += (perf_counter() - start) * 1000
        if sim.is_finished():
            self._record(sim, "finished")

    def change_map(self, name, seed):
        if name in MAP_IDS:
            seed, grid = load_map(name)
        else:
            grid = build_grid(name, seed)
        self.end_session(self.run.simulation, "map_changed")
        speed = self.panel.speed
        self.run.replace_grid(grid)
        self.scenario, self.seed = name, seed
        self.setup_view(grid)
        self.panel.speed = speed

    def handle_event(self, event):
        previous = self.run.simulation
        action = self.panel.handle_event(event)
        if action in ("prev_map", "next_map"):
            delta = 1 if action == "next_map" else -1
            names = MAP_IDS if self.scenario in MAP_IDS else SCENARIOS
            index = (names.index(self.scenario) + delta) % len(names)
            self.change_map(names[index], self.seed)
            return
        if action == "new_map":
            self.change_map(self.scenario, self.seed + 1)
            return

        # Fetch after handle_event because the selector can replace the simulation.
        sim = self.run.simulation
        if action == "method_changed":
            self.end_session(previous, "method_changed")
            self.accumulator = 0.0
        elif action == "start":
            sim.start()
        elif action == "pause":
            sim.pause()
            self.accumulator = 0.0
        elif action == "step":
            if not sim.is_finished():
                sim.start()
                self._step(sim)
                if sim.status == SimulationStatus.RUNNING:
                    sim.pause()
            self.accumulator = 0.0
        elif action == "reset":
            self.end_session(sim, "reset")
            sim.reset()
            self.accumulator = 0.0

    def advance(self, elapsed_time):
        sim = self.run.simulation
        if sim.status != SimulationStatus.RUNNING:
            self.accumulator = 0.0
            return
        self.accumulator += elapsed_time
        interval = 1.0 / self.panel.speed
        while self.accumulator >= interval:
            self._step(sim)
            self.accumulator -= interval
            if sim.is_finished():
                self.accumulator = 0.0
                break

    def draw(self):
        self.panel.refresh()
        sim = self.run.simulation
        robot = sim.robot
        # Hide an invalidated route without clearing the replanner's state.
        path = robot.planned_path if sim.planner.is_path_valid(robot) else []
        self.renderer.render(
            known_map=robot.known_map, start=robot.start, goal=robot.goal,
            robot_position=robot.position, path=path,
            visited_path=robot.traveled_path, panel=self.panel,
        )

def create_app(argv=None):

    parser = argparse.ArgumentParser(
        description="AI Robot Explorer"
    )

    maps = parser.add_mutually_exclusive_group()
    maps.add_argument("--scenario-file", metavar="PATH",
                      help="Read scenario and seed from a JSON preset.")
    maps.add_argument("--map-id", choices=MAP_IDS,
                      help="Replay a benchmark map. Arrows cycle the ten fixed layouts.")
    maps.add_argument(
        "--scenario",
        choices=SCENARIOS,
        default="default"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None
    )

    parser.add_argument(
        "--algorithm",
        choices=["bfs", "astar"],
        default="bfs"
    )

    policies = {"optimistic": pygame.K_1, "nearest": pygame.K_2, "smart": pygame.K_3}
    parser.add_argument("--policy", choices=policies, default="optimistic")
    args = parser.parse_args(argv)

    if args.scenario_file is not None:
        if args.seed is not None:
            parser.error("--scenario-file already specifies the seed")
        try:
            args.scenario, args.seed = load_scenario(args.scenario_file, SCENARIOS)
        except ValueError as exc:
            parser.error(str(exc))

    if args.map_id and args.seed is not None:
        parser.error("--map-id uses a fixed layout and cannot be combined with --seed")
    name = args.map_id or args.scenario
    seed = DEFAULT_CONFIG.RANDOM_SEED if args.seed is None else args.seed
    if args.map_id:
        seed, grid = load_map(name)
    else:
        grid = build_grid(name, seed)
    app = App(grid, name, seed)

    if args.algorithm == "astar":

        app.run.select(pygame.K_a)

    app.run.select(policies[args.policy])
    app.panel.refresh()

    print(
        "Scenario:", name, "| Seed:", seed,
        "| Algorithm:", app.run.algorithm_name, "| Policy:", app.run.policy_name
    )

    return app


def main():

    app = create_app()
    app.log_dir = Path(__file__).resolve().parent / "results" / "gui"
    clock = pygame.time.Clock()
    try:
        while True:
            elapsed_time = clock.tick(30) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                ):
                    return
                app.handle_event(event)
            app.advance(elapsed_time)
            app.draw()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            app.end_session(app.run.simulation, "exit")
        finally:
            app.renderer.close()


if __name__ == "__main__":
    main()
