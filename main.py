"""AI Robot Explorer. Switch with B/A and 1/2/3 or click the selector."""
import argparse

from dataclasses import replace
from math import ceil

from src.config import DEFAULT_CONFIG
from src.environment.scenario_manager import ScenarioManager
import pygame

from src.environment.map_generator import MapGenerator
from src.simulation import SimulationStatus
from src.ui.renderer import Renderer
from src.ui.run_selector import Run, SelectionPanel


class App:
    def __init__(self, grid):
        self.run = Run(grid)
        self.renderer = Renderer(
            rows=grid.rows,
            cols=grid.cols,
            panel_width=360,
            cell_size=max(25, ceil(500 / grid.rows))
            )
        self.panel = SelectionPanel(self.renderer, self.run)
        self.accumulator = 0.0

    def handle_event(self, event):
        action = self.panel.handle_event(event)
        # Fetch after handle_event because the selector can replace the simulation.
        sim = self.run.simulation
        if action == "method_changed":
            self.accumulator = 0.0
        elif action == "start":
            sim.start()
        elif action == "pause":
            sim.pause()
            self.accumulator = 0.0
        elif action == "step":
            if not sim.is_finished():
                sim.start()
                sim.step()
                if sim.status == SimulationStatus.RUNNING:
                    sim.pause()
            self.accumulator = 0.0
        elif action == "reset":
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
            sim.step()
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

    parser.add_argument(
        "--scenario",
        choices=[
            "default",
            "open",
            "hidden",
            "sealed",
            "wall",
            "zigzag",
            *ScenarioManager.DENSITIES
        ],
        default="default"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_CONFIG.RANDOM_SEED
    )

    parser.add_argument(
        "--algorithm",
        choices=["bfs", "astar"],
        default="bfs"
    )

    args = parser.parse_args(argv)

    if args.scenario == "default":

        config = replace(
            DEFAULT_CONFIG,
            RANDOM_SEED=args.seed
        )

        grid = MapGenerator(config).generate()

    else:

        grid = ScenarioManager.create(
            args.scenario,
            seed=args.seed
        )

    app = App(grid)

    if args.algorithm == "astar":

        app.run.select(pygame.K_a)

    app.panel.refresh()

    print(
        "Scenario:", args.scenario,
        "| Algorithm:", app.run.algorithm_name
    )

    return app
def main():

    app = create_app()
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
    finally:
        app.renderer.close()


if __name__ == "__main__":
    main()
