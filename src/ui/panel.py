
import pygame

from src.ui.button import Button


class ControlPanel:
    """Manages simulation controls and displays statistics."""

    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

        self.background_color = (35, 35, 35)
        self.text_color = (255, 255, 255)

        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 22)

        # Selected pathfinding algorithm
        self.algorithm = "BFS"

        # Simulation speed (steps per second)
        self.speed = 1

        # Simulation control buttons
        self.start_button = Button(
            x + 20, y + 100, 100, 40, "START", 22
        )

        self.pause_button = Button(
            x + 130, y + 100, 100, 40, "PAUSE", 22
        )

        self.step_button = Button(
            x + 240, y + 100, 100, 40, "STEP", 22
        )

        # Speed control buttons
        self.speed_up_button = Button(
            x + 20, y + 165, 50, 35, "+", 28
        )

        self.speed_down_button = Button(
            x + 80, y + 165, 50, 35, "-", 28
        )
    #----------------رسم پنل و اجرای اون -----------------------     
    
    def draw(self, surface):
        """Draw the control panel."""

        # Draw panel background
        pygame.draw.rect(
            surface,
            self.background_color,
            self.rect,
            border_radius=10,
        )

        # Draw title
        title = self.font.render(
            "SIMULATION CONTROL",
            True,
            self.text_color,
        )

        surface.blit(
            title,
            (self.rect.x + 20, self.rect.y + 20),
        )

        # Draw selected algorithm
        algorithm_text = self.small_font.render(
            f"Algorithm: {self.algorithm}",
            True,
            self.text_color,
        )

        surface.blit(
            algorithm_text,
            (self.rect.x + 20, self.rect.y + 65),
        )

        # Draw simulation control buttons
        self.start_button.draw(surface)
        self.pause_button.draw(surface)
        self.step_button.draw(surface)

        # Draw speed information
        speed_text = self.small_font.render(
            f"Speed: {self.speed} steps/sec",
            True,
            self.text_color,
        )

        surface.blit(
            speed_text,
            (self.rect.x + 150, self.rect.y + 170),
        )

        # Draw speed control buttons
        self.speed_up_button.draw(surface)
        self.speed_down_button.draw(surface)

    #-------------------برگردوندن رشته برای کار کردن دکمه ها-----------     
    def handle_event(self, event):
        """Handle user interactions with the control panel."""

        if self.start_button.handle_event(event):
            return "start"

        if self.pause_button.handle_event(event):
            return "pause"

        if self.step_button.handle_event(event):
            return "step"

        if self.speed_up_button.handle_event(event):
            self.speed = min(4, self.speed + 1)
            return "speed_changed"

        if self.speed_down_button.handle_event(event):
            self.speed = max(1, self.speed - 1)
            return "speed_changed"

        return None



         
