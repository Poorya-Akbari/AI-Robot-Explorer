

import pygame

from src.ui.button import Button


class ControlPanel:
    """Manages simulation controls and displays statistics."""

    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

        self.background_color = (35, 35, 35)
        self.text_color = (255, 255, 255)
        self.secondary_color = (190, 190, 190)

        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 22)

        self.algorithm = "BFS"
        self.speed = 1

        # Simulation statistics
        self.stats = {
            "status": "READY",
            "distance": 0,
            "expanded_nodes": 0,
            "replanning_count": 0,
            "known_percent": 0.0,
            "execution_time": 0.0,
        }

        # Main control buttons
        self.start_button = Button(
            x + 20, y + 105, 90, 40, "START", 22
        )

        self.pause_button = Button(
            x + 120, y + 105, 90, 40, "PAUSE", 22
        )

        self.step_button = Button(
            x + 220, y + 105, 90, 40, "STEP", 22
        )

        self.reset_button = Button(
            x + 20, y + 155, 290, 40, "RESET", 22
        )

        # Speed controls
        self.speed_up_button = Button(
            x + 20, y + 225, 50, 35, "+", 28
        )

        self.speed_down_button = Button(
            x + 80, y + 225, 50, 35, "-", 28
        )

    def update_stats(self, simulation):
        """Read current statistics from the simulation."""

        robot = simulation.robot
        planner = simulation.planner

        known_cells = sum(
            cell != -1
            for row in robot.known_map
            for cell in row
        )

        total_cells = robot.rows * robot.cols

        self.stats = {
            "status": simulation.status.value,
            "distance": robot.distance,
            "expanded_nodes": planner.total_expanded_nodes,
            "replanning_count": planner.replanning_count,
            "known_percent": (
                known_cells / total_cells * 100
                if total_cells else 0.0
            ),
            "execution_time": planner.total_execution_time,
        }

    def draw_text(self, surface, text, x, y, font=None, color=None):
        """Draw a text line."""

        if font is None:
            font = self.small_font

        if color is None:
            color = self.text_color

        rendered = font.render(str(text), True, color)
        surface.blit(rendered, (x, y))

    def draw(self, surface):
        """Draw the control panel and statistics."""

        pygame.draw.rect(
            surface,
            self.background_color,
            self.rect,
            border_radius=10,
        )

        x = self.rect.x + 20
        y = self.rect.y

        self.draw_text(
            surface,
            "SIMULATION CONTROL",
            x,
            y + 20,
            self.font,
        )

        self.draw_text(
            surface,
            f"Algorithm: {self.algorithm}",
            x,
            y + 65,
        )

        # Control buttons
        self.start_button.draw(surface)
        self.pause_button.draw(surface)
        self.step_button.draw(surface)
        self.reset_button.draw(surface)

        # Speed controls
        self.draw_text(
            surface,
            f"Speed: {self.speed} steps/sec",
            x + 140,
            y + 233,
        )

        self.speed_up_button.draw(surface)
        self.speed_down_button.draw(surface)

        # Statistics
        stats_y = y + 290

        pygame.draw.line(
            surface,
            (90, 90, 90),
            (x, stats_y - 15),
            (self.rect.right - 20, stats_y - 15),
            1,
        )

        self.draw_text(
            surface,
            "SIMULATION STATISTICS",
            x,
            stats_y,
            self.font,
        )

        stats_y += 40

        self.draw_text(
            surface,
            f"Status: {self.stats['status']}",
            x,
            stats_y,
        )

        stats_y += 30

        self.draw_text(
            surface,
            f"Distance: {self.stats['distance']}",
            x,
            stats_y,
        )

        stats_y += 30

        self.draw_text(
            surface,
            f"Expanded nodes: {self.stats['expanded_nodes']}",
            x,
            stats_y,
        )

        stats_y += 30

        self.draw_text(
            surface,
            f"Replanning count: {self.stats['replanning_count']}",
            x,
            stats_y,
        )

        stats_y += 30

        self.draw_text(
            surface,
            f"Map explored: {self.stats['known_percent']:.1f}%",
            x,
            stats_y,
        )

        stats_y += 30

        self.draw_text(
            surface,
            f"Planning time: {self.stats['execution_time']:.4f} s",
            x,
            stats_y,
        )

    def handle_event(self, event):
        """Handle user interactions."""

        if self.start_button.handle_event(event):
            return "start"

        if self.pause_button.handle_event(event):
            return "pause"

        if self.step_button.handle_event(event):
            return "step"

        if self.reset_button.handle_event(event):
            return "reset"

        if self.speed_up_button.handle_event(event):
            self.speed = min(4, self.speed + 1)
            return "speed_changed"

        if self.speed_down_button.handle_event(event):
            self.speed = max(1, self.speed - 1)
            return "speed_changed"

        return None
