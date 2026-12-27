
import pygame

from src.ui.panel import ControlPanel


def main():
    pygame.init()

    screen = pygame.display.set_mode((350, 250))
    pygame.display.set_caption("Control Panel Test")

    # Create control panel
    panel = ControlPanel(
    x=0,
    y=0,
    width=400,
    height=250,
)

    clock = pygame.time.Clock()
    running = True

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            # Handle panel events
            action = panel.handle_event(event)

            if action is not None:
                print("Action:", action)
                print("Current speed:", panel.speed)

        # Draw screen
        screen.fill((220, 220, 220))

        panel.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
