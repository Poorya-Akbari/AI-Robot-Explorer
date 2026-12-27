import pygame

from src.config import UNKNOWN, FREE, OBSTACLE
from src.ui.renderer import Renderer


def main():
    rows = 10
    cols = 10

    renderer = Renderer(
    rows=rows,
    cols=cols,
    cell_size=70,
)

    # Create an initially unknown map
    known_map = [
        [UNKNOWN for _ in range(cols)]
        for _ in range(rows)
    ]

    # Simulate the cells discovered by the robot
    discovered_cells = [
        (0, 0), (0, 1), (0, 2),
        (1, 0), (1, 1), (1, 2),
        (2, 0), (2, 1), (2, 2),
        (3, 0), (3, 1), (3, 2),
        (4, 0), (4, 1), (4, 2),
        (4, 3), (4, 4),
        (5, 0), (5, 1),
        (6, 0), (6, 1),
    ]

    for row, col in discovered_cells:
        known_map[row][col] = FREE

    # Add discovered obstacles
    obstacles = [
        (2, 1),
        (3, 2),
        (5, 1),
    ]

    for row, col in obstacles:
        known_map[row][col] = OBSTACLE

    start = (0, 0)
    goal = (9, 9)

    # Actual traveled path
    visited_path = [
        (0, 0),
        (1, 0),
        (2, 0),
        (3, 0),
        (4, 0),
    ]

    # Robot must be at the end of traveled path
    robot_position = visited_path[-1]

    # Planned path
    path = [
        (4, 0),
        (4, 1),
        (4, 2),
        (4, 3),
        (4, 4),
        (5, 4),
        (6, 4),
        (7, 4),
        (8, 4),
        (9, 4),
        (9, 5),
        (9, 6),
        (9, 7),
        (9, 8),
        (9, 9),
    ]

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        renderer.render(
            known_map=known_map,
            start=start,
            goal=goal,
            robot_position=robot_position,
            path=path,
            visited_path=visited_path,
        )

        renderer.tick(30)

    renderer.close()


if __name__ == "__main__":
    main()
