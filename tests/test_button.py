
import pygame

from src.ui.button import Button


def main():
    pygame.init()

    screen = pygame.display.set_mode((500, 300))
    pygame.display.set_caption("Button Test")

    button = Button(
        x=150,
        y=100,
        width=200,
        height=60,
        text="START",
        font_size=32,
    )

    clock = pygame.time.Clock()
    running = True
    clicked = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if button.handle_event(event):
                clicked = True
                print("Button clicked!")

        screen.fill((230, 230, 230))

        button.draw(screen)

        if clicked:
            font = pygame.font.Font(None, 30)
            message = font.render(
                "Button works!",
                True,
                (0, 150, 0),
            )
            screen.blit(message, (170, 190))

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
