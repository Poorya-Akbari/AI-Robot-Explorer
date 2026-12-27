
import pygame

from src.algorithms.bfs import BFS
from src.environment.map_generator import MapGenerator
from src.simulation import Simulation, SimulationStatus
from src.ui.renderer import Renderer
from src.ui.panel import ControlPanel


def main():
    # 1. Generate the environment
    grid = MapGenerator().generate()

    # 2. Initialize the pathfinding algorithm
    bfs = BFS()

    # 3. Create the simulation
    simulation = Simulation(
        grid=grid,
        algorithm=bfs.search,
    )

    # 4. Initialize the renderer
    renderer = Renderer(
        rows=grid.rows,
        cols=grid.cols,
        cell_size=30,
        panel_width=360,
    )

    # 5. Initialize the control panel
    panel = ControlPanel(
        x=renderer.map_width,
        y=0,
        width=renderer.panel_width,
        height=renderer.height,
    )

    # 6. Main loop
    clock = pygame.time.Clock()
    accumulator = 0.0
    running = True

    while running:
        elapsed_time = clock.tick(30) / 1000.0

        # Handle events
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            action = panel.handle_event(event)

            if action == "start":
                simulation.start()

            elif action == "pause":
                simulation.pause()

            elif action == "step":
                if not simulation.is_finished():

                    if simulation.status == SimulationStatus.RUNNING:
                        simulation.pause()

                    simulation.start()
                    simulation.step()

                    if simulation.status == SimulationStatus.RUNNING:
                        simulation.pause()

                accumulator = 0.0

            elif action == "reset":
                simulation.reset()
                accumulator = 0.0

        # Automatic simulation updates
        if simulation.status == SimulationStatus.RUNNING:

            accumulator += elapsed_time
            step_interval = 1.0 / panel.speed

            while accumulator >= step_interval:
                simulation.step()
                accumulator -= step_interval

                if simulation.is_finished():
                    accumulator = 0.0
                    break

        else:
            accumulator = 0.0

        # Update panel statistics
        panel.update_stats(simulation)

        # Render the current simulation state
        renderer.render(
            known_map=simulation.robot.known_map,
            start=simulation.robot.start,
            goal=simulation.robot.goal,
            robot_position=simulation.robot.position,
            path=simulation.robot.planned_path,
            visited_path=simulation.robot.traveled_path,
            panel=panel,
        )

    # 7. Close application
    renderer.close()


if __name__ == "__main__":
    main()
