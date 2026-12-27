
import pygame


class Button:
    """A reusable button component for the user interface."""

    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        font_size: int = 24,
    ):
        self.rect = pygame.Rect(x, y, width, height)

        self.text = text
        self.font = pygame.font.Font(None, font_size)

        self.background_color = (50, 50, 50)
        self.hover_color = (80, 80, 80)
        self.text_color = (255, 255, 255)

        self.is_hovered = False

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the button on the given surface."""

        mouse_position = pygame.mouse.get_pos()
        self.is_hovered = self.rect.collidepoint(mouse_position)

        color = (
            self.hover_color
            if self.is_hovered
            else self.background_color
        )

        pygame.draw.rect(
            surface,
            color,
            self.rect,
            border_radius=8,
        )

        text_surface = self.font.render(
            self.text,
            True,
            self.text_color,
        )

        text_rect = text_surface.get_rect(
            center=self.rect.center
        )

        surface.blit(text_surface, text_rect)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Check whether the button was clicked."""

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                return True

        return False

