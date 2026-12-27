
import pygame


class Renderer:
    """Handles the visual rendering of the AI Robot Explorer."""

    def __init__(
        self,
        rows: int,
        cols: int,
        cell_size: int = 30,
    ):
        pygame.init()

        self.rows = rows
        self.cols = cols
        self.cell_size = cell_size

        self.width = cols * cell_size
        self.height = rows * cell_size

        self.screen = pygame.display.set_mode(
            (self.width, self.height)
        )

        pygame.display.set_caption("AI Robot Explorer")

        self.clock = pygame.time.Clock()

    def clear(self) -> None:
        """Clear the screen before drawing a new frame."""
        self.screen.fill((240, 240, 240))

    def draw_grid(self) -> None:
        """Draw grid lines."""
        for row in range(self.rows + 1):
            y = row * self.cell_size
            pygame.draw.line(
                self.screen,
                (200, 200, 200),
                (0, y),
                (self.width, y),
            )

        for col in range(self.cols + 1):
            x = col * self.cell_size
            pygame.draw.line(
                self.screen,
                (200, 200, 200),
                (x, 0),
                (x, self.height),
            )

    def update(self) -> None:
        """Update the display."""
        pygame.display.flip()

    def close(self) -> None:
        """Close Pygame."""
        pygame.quit()
    #-----------------------------------نمایش رنگ خانه ها----------------------------------
    COLORS = {
    "unknown": (160, 160, 160),  # خاکستری= ناشناخته
    "free": (255, 255, 255),     # سفید=ازاد
    "obstacle": (220, 40, 40),   # قرمز=مانع
    }  
        
    #----------------------------------------نمایش نقشه ای که رباط میبینه--------------------------
    def draw_map(self, known_map: list[list[int]]) -> None:
        """Draw the known map."""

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

    #------------------------------- مسیر برنامه‌ریزی‌شده حرکت رباط (مربع های ابی)--------------------------
    def draw_path(
        self,
        path: list[tuple[int, int]],
    ) -> None:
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
                (50, 120, 220),
                rect,
            )
    #-----------------------------------مسیر طی شده توسط رباط (دایره های نارنجی)------------------------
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
                (255, 165, 0),
                center,
                radius,
            )
    #------------------------------------------------نمایش رباط رنگ سبز---------
    def draw_robot(
        self,
        position: tuple[int, int],
    ) -> None:
        """Draw the robot at its current position."""

        row, col = position

        center = (
            col * self.cell_size + self.cell_size // 2,
            row * self.cell_size + self.cell_size // 2,
        )

        pygame.draw.circle(
            self.screen,
            (0, 180, 80),
            center,
            self.cell_size // 3,
        )
    #------------نمایش نقطه شروع(فیروزه ای) و (طلایی) پایان------------------
    def draw_start(
        self,
        position: tuple[int, int],
    ) -> None:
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
            (0, 150, 200),
            rect,
            width=3,
        )

    def draw_goal(
        self,
        position: tuple[int, int],
    ) -> None:
        """Draw the goal position."""

        row, col = position

        center = (
            col * self.cell_size + self.cell_size // 2,
            row * self.cell_size + self.cell_size // 2,
        )

        pygame.draw.circle(
            self.screen,
            (255, 215, 0),
            center,
            self.cell_size // 3,
        )
    #-----------------------متد رندرر برای رسم نهایی نقشه - این متدو توی کلاس مین برای ساخته شدنه نقشه صدا کن----------------

    def render(
        self,
        known_map: list[list[int]],
        start: tuple[int, int],
        goal: tuple[int, int],
        robot_position: tuple[int, int],
        path: list[tuple[int, int]] | None = None,
        visited_path: list[tuple[int, int]] | None = None,
    ) -> None:
        """Render the complete simulation state."""

        self.clear()

        # Draw the known environment
        self.draw_map(known_map)

        # Draw planned and traveled paths
        if path:
            self.draw_path(path)

        if visited_path:
            self.draw_visited_path(visited_path)

        # Draw start, goal, and robot
        self.draw_start(start)
        self.draw_goal(goal)
        self.draw_robot(robot_position)

        # Draw grid lines on top
        self.draw_grid()

        self.update()
     
     
    def tick(self, fps: int = 30) -> None:
     """Control the rendering frame rate."""
     self.clock.tick(fps)
