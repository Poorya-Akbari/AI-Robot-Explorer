
import pygame


class Renderer:
    """Handles rendering of the robot simulation and control panel."""

    COLORS = {
        "background": (240, 240, 240),
        "unknown": (160, 160, 160),
        "free": (255, 255, 255),
        "obstacle": (220, 40, 40),
        "grid": (200, 200, 200),
        "planned_path": (50, 120, 220),
        "visited_path": (255, 165, 0),
        "robot": (0, 180, 80),
        "start": (0, 150, 200),
        "goal": (255, 215, 0),
    }

    def __init__(
        self,
        rows: int,
        cols: int,
        cell_size: int = 30,
        panel_width: int = 360,
    ):
        pygame.init()

        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size

        self.map_width = cols * cell_size
        self.panel_width = panel_width

        self.width = self.map_width + panel_width
        self.height = rows * cell_size

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )

        pygame.display.set_caption("AI Robot Explorer")

        self.clock = pygame.time.Clock()

    def clear(self) -> None:
        """Clear the screen before drawing a new frame."""
        self.screen.fill(self.COLORS["background"])

    def draw_map(self, known_map: list[list[int]]) -> None:
        """Draw the robot's known map."""

        for row in range(self.rows):
            for col in range(self.cols):

                cell = known_map[row][col]

                if cell == -1:
                    color = self.COLORS["unknown"]
                elif cell == 0:
                    color = self.COLORS["free"]
                elif cell == 1:
                    color = self.COLORS["obstacle"]
                else:
                    continue

                rect = pygame.Rect(
                    col * self.cell_size,
                    row * self.cell_size,
                    self.cell_size,
                    self.cell_size,
                )

                pygame.draw.rect(self.screen, color, rect)

    def draw_grid(self) -> None:
        """Draw grid lines over the map only."""

        for row in range(self.rows + 1):
            y = row * self.cell_size

            pygame.draw.line(
                self.screen,
                self.COLORS["grid"],
                (0, y),
                (self.map_width, y),
            )

        for col in range(self.cols + 1):
            x = col * self.cell_size

            pygame.draw.line(
                self.screen,
                self.COLORS["grid"],
                (x, 0),
                (x, self.height),
            )

    def draw_path(self, path: list[tuple[int, int]]) -> None:
        """Draw the planned path."""

        if not path:
            return

        path_size = self.cell_size // 2
        offset = (self.cell_size - path_size) // 2

        for row, col in path:
            rect = pygame.Rect(
                col * self.cell_size + offset,
                row * self.cell_size + offset,
                path_size,
                path_size,
            )

            pygame.draw.rect(
                self.screen,
                self.COLORS["planned_path"],
                rect,
            )

    def draw_visited_path(
        self,
        visited_path: list[tuple[int, int]],
    ) -> None:
        """Draw the path already traveled by the robot."""

        radius = self.cell_size // 6

        for row, col in visited_path:
            center = (
                col * self.cell_size + self.cell_size // 2,
                row * self.cell_size + self.cell_size // 2,
            )

            pygame.draw.circle(
                self.screen,
                self.COLORS["visited_path"],
                center,
                radius,
            )

    def draw_robot(self, position: tuple[int, int]) -> None:
        """Draw the robot."""

        row, col = position

        center = (
            col * self.cell_size + self.cell_size // 2,
            row * self.cell_size + self.cell_size // 2,
        )

        pygame.draw.circle(
            self.screen,
            self.COLORS["robot"],
            center,
            self.cell_size // 3,
        )

    def draw_start(self, position: tuple[int, int]) -> None:
        """Draw the starting position."""

        row, col = position

        rect = pygame.Rect(
            col * self.cell_size + 4,
            row * self.cell_size + 4,
            self.cell_size - 8,
            self.cell_size - 8,
        )

        pygame.draw.rect(
            self.screen,
            self.COLORS["start"],
            rect,
            width=3,
        )

    def draw_goal(self, position: tuple[int, int]) -> None:
        """Draw the goal position."""

        row, col = position

        center = (
            col * self.cell_size + self.cell_size // 2,
            row * self.cell_size + self.cell_size // 2,
        )

        pygame.draw.circle(
            self.screen,
            self.COLORS["goal"],
            center,
            self.cell_size // 3,
        )

    def render(
        self,
        known_map: list[list[int]],
        start: tuple[int, int],
        goal: tuple[int, int],
        robot_position: tuple[int, int],
        path: list[tuple[int, int]] | None = None,
        visited_path: list[tuple[int, int]] | None = None,
        panel=None,
    ) -> None:
        """Render the complete simulation state."""

        self.clear()

        self.draw_map(known_map)

        if path:
            self.draw_path(path)

        if visited_path:
            self.draw_visited_path(visited_path)

        self.draw_start(start)
        self.draw_goal(goal)
        self.draw_robot(robot_position)

        self.draw_grid()

        # Draw the control panel beside the map
        if panel is not None:
            panel.draw(self.screen)

        self.update()

    def update(self) -> None:
        """Update the display."""
        pygame.display.flip()

    def tick(self, fps: int = 30) -> None:
        """Control rendering frame rate."""
        self.clock.tick(fps)

    def close(self) -> None:
        """Close Pygame."""
        pygame.quit()
