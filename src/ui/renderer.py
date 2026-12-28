
import math
import pygame


class Renderer:
    """Renders the robot simulation with a pastel cartoon visual style."""

    COLORS = {
        "background": (204, 235, 230),
        "unknown": (55, 112, 124),
        "free": (231, 247, 244),
        "obstacle": (91, 145, 158),
        "grid": (157, 190, 185),
        "planned_path": (35, 125, 235),
        "visited_path": (255, 164, 37),
        "robot": (40, 174, 158),
        "start": (31, 177, 119),
        "goal": (255, 196, 49),
    }

    OUTLINE = (48, 76, 81)
    DARK_OUTLINE = (35, 64, 72)
    TILE_SHADOW = (187, 220, 214)
    ROBOT_TEAL = (43, 174, 160)
    ROBOT_DARK = (22, 126, 124)
    ROBOT_ORANGE = (255, 171, 83)
    ROBOT_LIGHT = (255, 207, 135)
    WHITE = (247, 252, 249)

    def __init__(
        self,
        rows: int,
        cols: int,
        cell_size: int = 25,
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

    def cell_rect(self, row, col, inset=0):
        s = self.cell_size
        return pygame.Rect(
            col * s + inset,
            row * s + inset,
            s - 2 * inset,
            s - 2 * inset,
        )

    def clear(self):
        self.screen.fill(self.COLORS["background"])

    def draw_free_cell(self, row, col):
        s = self.cell_size
        rect = self.cell_rect(row, col, 1)

        shadow = rect.move(0, 1)
        pygame.draw.rect(
            self.screen,
            self.TILE_SHADOW,
            shadow,
            border_radius=max(2, s // 9),
        )

        pygame.draw.rect(
            self.screen,
            self.COLORS["free"],
            rect,
            border_radius=max(2, s // 9),
        )

        pygame.draw.rect(
            self.screen,
            (210, 235, 230),
            rect,
            width=1,
            border_radius=max(2, s // 9),
        )

    def draw_unknown_cell(self, row, col):
        s = self.cell_size
        rect = self.cell_rect(row, col, 1)

        pygame.draw.rect(
            self.screen,
            (38, 91, 105),
            rect.move(0, 1),
            border_radius=max(2, s // 9),
        )

        pygame.draw.rect(
            self.screen,
            self.COLORS["unknown"],
            rect,
            border_radius=max(2, s // 9),
        )

        # Subtle texture
        if s >= 28:
            center = rect.center
            pygame.draw.circle(
                self.screen,
                (62, 122, 132),
                (center[0], center[1]),
                max(1, s // 18),
            )

    def draw_obstacle(self, row, col):
        """Draw a small mechanical device inside an obstacle cell."""

        s = self.cell_size
        rect = self.cell_rect(row, col, max(1, s // 13))

        radius = max(3, s // 8)
        border = max(1, s // 13)

        # Shadow
        pygame.draw.rect(
            self.screen,
            (42, 91, 102),
            rect.move(0, max(1, s // 16)),
            border_radius=radius,
        )

        # Main dark outline
        pygame.draw.rect(
            self.screen,
            self.OUTLINE,
            rect,
            border_radius=radius,
        )

        inner = rect.inflate(-border * 2, -border * 2)

        # Lower mechanical body
        lower = pygame.Rect(
            inner.x,
            inner.y + int(inner.height * 0.53),
            inner.width,
            inner.height - int(inner.height * 0.53),
        )

        pygame.draw.rect(
            self.screen,
            (94, 151, 164),
            lower,
            border_radius=max(2, radius - 1),
        )

        # Upper light panel
        upper = pygame.Rect(
            inner.x + border,
            inner.y + border,
            inner.width - border * 2,
            int(inner.height * 0.48),
        )

        pygame.draw.rect(
            self.screen,
            (190, 211, 224),
            upper,
            border_radius=max(2, radius - 1),
        )

        pygame.draw.rect(
            self.screen,
            (220, 235, 239),
            upper,
            width=max(1, border // 2),
            border_radius=max(2, radius - 1),
        )

        # Small indicator light
        light_center = (
            inner.x + max(3, inner.width // 5),
            lower.centery,
        )
        light_radius = max(1, s // 10)

        pygame.draw.circle(
            self.screen,
            self.DARK_OUTLINE,
            light_center,
            light_radius + 1,
        )
        pygame.draw.circle(
            self.screen,
            (72, 218, 196),
            light_center,
            light_radius,
        )

    def draw_map(self, known_map):
        for row in range(self.rows):
            for col in range(self.cols):
                cell = known_map[row][col]

                if cell == -1:
                    self.draw_unknown_cell(row, col)

                elif cell == 0:
                    self.draw_free_cell(row, col)

                elif cell == 1:
                    self.draw_obstacle(row, col)

    def draw_grid(self):
        s = self.cell_size

        for row in range(self.rows + 1):
            y = row * s
            pygame.draw.line(
                self.screen,
                self.COLORS["grid"],
                (0, y),
                (self.map_width, y),
                max(1, s // 25),
            )

        for col in range(self.cols + 1):
            x = col * s
            pygame.draw.line(
                self.screen,
                self.COLORS["grid"],
                (x, 0),
                (x, self.height),
                max(1, s // 25),
            )

    def draw_path(self, path):
        """Draw planned path using blue rounded squares."""

        if not path:
            return

        s = self.cell_size
        size = max(4, s // 3)

        for row, col in path:
            center = (
                col * s + s // 2,
                row * s + s // 2,
            )

            rect = pygame.Rect(0, 0, size, size)
            rect.center = center

            pygame.draw.rect(
                self.screen,
                (15, 91, 178),
                rect.move(0, 1),
                border_radius=max(2, size // 5),
            )

            pygame.draw.rect(
                self.screen,
                self.COLORS["planned_path"],
                rect,
                border_radius=max(2, size // 5),
            )

    def draw_visited_path(self, visited_path):
        """Draw traveled cells using orange dots."""

        s = self.cell_size
        radius = max(2, s // 8)

        for row, col in visited_path:
            center = (
                col * s + s // 2,
                row * s + s // 2,
            )

            pygame.draw.circle(
                self.screen,
                (230, 129, 25),
                (center[0], center[1] + 1),
                radius + 1,
            )

            pygame.draw.circle(
                self.screen,
                self.COLORS["visited_path"],
                center,
                radius,
            )

    def draw_robot(self, position):
        """Draw a cute orange and turquoise cartoon robot."""

        row, col = position
        s = self.cell_size

        cx = col * s + s // 2
        cy = row * s + s // 2

        # Scale the character to fit its grid cell
        k = s / 40.0

        def p(x, y):
            return (int(cx + x * k), int(cy + y * k))

        def r(x, y, w, h):
            return pygame.Rect(
                int(cx + x * k),
                int(cy + y * k),
                max(1, int(w * k)),
                max(1, int(h * k)),
            )

        def circle(color, x, y, radius):
            pygame.draw.circle(
                self.screen,
                color,
                p(x, y),
                max(1, int(radius * k)),
            )

        # Soft shadow
        pygame.draw.ellipse(
            self.screen,
            (153, 191, 184),
            r(-12, 12, 24, 7),
        )

        # Antenna
        pygame.draw.line(
            self.screen,
            self.OUTLINE,
            p(0, -17),
            p(0, -12),
            max(1, int(2 * k)),
        )
        circle(self.OUTLINE, 0, -18, 3)
        circle((245, 77, 93), 0, -18, 2)

        # Side arms
        for side in (-1, 1):
            pygame.draw.line(
                self.screen,
                self.OUTLINE,
                p(side * 10, 2),
                p(side * 15, 7),
                max(1, int(3 * k)),
            )
            pygame.draw.line(
                self.screen,
                self.ROBOT_ORANGE,
                p(side * 10, 2),
                p(side * 15, 7),
                max(1, int(2 * k)),
            )

            circle(self.OUTLINE, side * 15, 7, 2)
            circle(self.ROBOT_LIGHT, side * 15, 7, 1)

        # Body
        body = r(-10, -1, 20, 19)

        pygame.draw.ellipse(
            self.screen,
            self.OUTLINE,
            body.inflate(int(3 * k), int(2 * k)),
        )
        pygame.draw.ellipse(
            self.screen,
            self.ROBOT_TEAL,
            body,
        )

        # Body highlight
        pygame.draw.arc(
            self.screen,
            (110, 224, 204),
            r(-8, 0, 16, 15),
            math.radians(35),
            math.radians(145),
            max(1, int(2 * k)),
        )

        # Small chest panel
        pygame.draw.rect(
            self.screen,
            self.ROBOT_DARK,
            r(3, 5, 6, 8),
            border_radius=max(1, int(2 * k)),
        )
        pygame.draw.rect(
            self.screen,
            (69, 220, 184),
            r(4, 6, 4, 5),
            border_radius=max(1, int(k)),
        )

        # Head outline
        head = r(-10, -13, 20, 17)

        pygame.draw.ellipse(
            self.screen,
            self.OUTLINE,
            head.inflate(int(3 * k), int(2 * k)),
        )

        # Orange head
        pygame.draw.ellipse(
            self.screen,
            self.ROBOT_ORANGE,
            head,
        )

        # Head highlight
        pygame.draw.arc(
            self.screen,
            self.ROBOT_LIGHT,
            r(-8, -12, 16, 13),
            math.radians(25),
            math.radians(155),
            max(1, int(2 * k)),
        )

        # Eyes
        for ex in (-4, 4):
            circle(self.OUTLINE, ex, -7, 2.8)
            circle((230, 240, 235), ex, -7, 2)
            circle((63, 83, 91), ex, -7, 1)
            circle(self.WHITE, ex - 0.5, -7.7, 0.55)

        # Neck / head ring
        pygame.draw.arc(
            self.screen,
            self.OUTLINE,
            r(-10, -5, 20, 7),
            math.radians(0),
            math.radians(180),
            max(1, int(2 * k)),
        )

        pygame.draw.line(
            self.screen,
            (100, 230, 205),
            p(-8, -3),
            p(8, -3),
            max(1, int(2 * k)),
        )

    def draw_start(self, position):
        row, col = position
        s = self.cell_size

        cx = col * s + s // 2
        cy = row * s + s // 2
        radius = max(4, s // 3)

        points = [
            (cx, cy - radius),
            (cx + radius, cy),
            (cx, cy + radius),
            (cx - radius, cy),
        ]

        pygame.draw.polygon(
            self.screen,
            self.DARK_OUTLINE,
            points,
        )

        inner = [
            (cx, cy - radius + 2),
            (cx + radius - 2, cy),
            (cx, cy + radius - 2),
            (cx - radius + 2, cy),
        ]

        pygame.draw.polygon(
            self.screen,
            self.COLORS["start"],
            inner,
        )

    def draw_goal(self, position):
        """Draw the destination as a yellow five-pointed star."""

        row, col = position
        s = self.cell_size

        cx = col * s + s // 2
        cy = row * s + s // 2

        outer = max(5, s * 0.39)
        inner = outer * 0.46

        points = []

        for i in range(10):
            angle = -math.pi / 2 + i * math.pi / 5
            radius = outer if i % 2 == 0 else inner

            points.append((
                int(cx + math.cos(angle) * radius),
                int(cy + math.sin(angle) * radius),
            ))

        pygame.draw.polygon(
            self.screen,
            self.OUTLINE,
            points,
        )

        smaller = [
            (
                int(cx + (x - cx) * 0.88),
                int(cy + (y - cy) * 0.88),
            )
            for x, y in points
        ]

        pygame.draw.polygon(
            self.screen,
            self.COLORS["goal"],
            smaller,
        )

    def render(
        self,
        known_map,
        start,
        goal,
        robot_position,
        path=None,
        visited_path=None,
        panel=None,
    ):
        self.clear()
        self.draw_map(known_map)
        self.draw_grid()

        if path:
            self.draw_path(path)

        if visited_path:
            self.draw_visited_path(visited_path)

        self.draw_start(start)
        self.draw_goal(goal)
        self.draw_robot(robot_position)

        if panel is not None:
            panel.draw(self.screen)

        self.update()

    def update(self):
        pygame.display.flip()

    def tick(self, fps=30):
        self.clock.tick(fps)

    def close(self):
        pygame.quit()
