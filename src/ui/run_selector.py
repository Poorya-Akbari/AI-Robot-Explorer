"""Pathfinder and exploration controls for the team Pygame panel."""

import pygame as pg

from src.algorithms.astar import astar
from src.algorithms.bfs import BFS
from src.simulation import ExplorationPolicy, Simulation
from src.ui.panel import ControlPanel
from src.ui.button import Button


def bfs(grid, start, goal):
    """Match A*'s call signature and give Metrics a meaningful function name."""
    return BFS().search(grid, start, goal)


ALGORITHMS = {pg.K_b: bfs, pg.K_a: astar}
POLICIES = {
    pg.K_1: ExplorationPolicy.OPTIMISTIC,
    pg.K_2: ExplorationPolicy.NEAREST_FRONTIER,
    pg.K_3: ExplorationPolicy.SMART_FRONTIER,
}

# Keyboard shortcut, visible shortcut, button label.
PLANNERS = [(pg.K_b, "B", "BFS"), (pg.K_a, "A", "A*")]
STRATEGIES = [(pg.K_1, "1", "Optimistic"), (pg.K_2, "2", "Nearest"), (pg.K_3, "3", "Smart")]
POLICY_LABELS = {pg.K_1: "Optimistic", pg.K_2: "Nearest Frontier", pg.K_3: "Smart Frontier"}


class Run:
    """One real map, with a fresh robot whenever the selected method changes."""

    def __init__(self, grid):
        self.algorithm_key = pg.K_b
        self.policy_key = pg.K_1
        self.simulation = Simulation(grid=grid, algorithm=bfs, policy=POLICIES[self.policy_key])

    @property
    def algorithm_name(self):
        return "A*" if self.algorithm_key == pg.K_a else "BFS"

    @property
    def policy_name(self):
        return POLICY_LABELS[self.policy_key]

    def replace_grid(self, grid):
        self.simulation = Simulation(
            grid=grid,
            algorithm=ALGORITHMS[self.algorithm_key],
            policy=POLICIES[self.policy_key],
            max_steps=self.simulation.max_steps,
        )

    def select(self, key):
        """Return True only when a new simulation was created."""
        if key in (self.algorithm_key, self.policy_key):
            return False
        if key not in ALGORITHMS and key not in POLICIES:
            return False
        algorithm_key = key if key in ALGORITHMS else self.algorithm_key
        policy_key = key if key in POLICIES else self.policy_key

        old = self.simulation
        self.simulation = Simulation(
            grid=old.grid,
            algorithm=ALGORITHMS[algorithm_key],
            policy=POLICIES[policy_key],
            max_steps=old.max_steps,
        )
        self.algorithm_key, self.policy_key = algorithm_key, policy_key
        return True


class SelectionPanel(ControlPanel):
    """Keep the original controls and draw a separate strip below the map."""

    BAR_HEIGHT = 80
    ACTIVE = (86, 224, 188)
    BASE = (42, 59, 78)
    DARK = (16, 29, 42)
    LIGHT = (244, 249, 253)

    def __init__(self, renderer, run):
        super().__init__(x=renderer.map_width, y=0,
                         width=renderer.panel_width, height=renderer.height)
        x = self.rect.x
        self.map_label = "Default"
        self.map_seed = None
        self.prev_map = Button(x + 150, 54, 34, 36, "<", 26)
        self.next_map = Button(x + 276, 54, 34, 36, ">", 26)
        self.reset_button.rect.width = 140
        self.new_map = Button(x + 170, 155, 140, 40, "NEW MAP", 22)
        self.run = run
        self.algorithm = run.algorithm_name
        screen = pg.display.get_surface()
        w, h = screen.get_size()
        # The map coordinates and the original panel's hit boxes stay unchanged.
        self.bar = pg.Rect(0, h, w, self.BAR_HEIGHT)
        renderer.screen = pg.display.set_mode((w, h + self.BAR_HEIGHT))
        self._last_caption = None
        self.choices = {}
        self.label_font = pg.font.Font(None, 18)
        self.choice_font = pg.font.Font(None, 23)
        self.key_font = pg.font.Font(None, 19)
        gap = 8
        self.split = round(w * 0.34)
        for items, left, right in ((PLANNERS, 16, self.split-10),
                                   (STRATEGIES, self.split+10, w-16)):
            width = (right - left - gap * (len(items)-1)) // len(items)
            for i, (key, _, _) in enumerate(items):
                self.choices[key] = pg.Rect(left + i*(width+gap), h+29, width, 39)
        self.refresh()

    def refresh(self):
        self.update_stats(self.run.simulation)
        self.algorithm = self.run.algorithm_name
        status = self.run.simulation.status.value
        title = f"Robot Explorer   |   {self.algorithm}   |   {self.run.policy_name}   |   {status}"
        if title != self._last_caption:
            pg.display.set_caption(title)
            self._last_caption = title

    def handle_event(self, event):
        if self.prev_map.handle_event(event):
            return "prev_map"
        if self.next_map.handle_event(event):
            return "next_map"
        if self.map_seed is not None and self.new_map.handle_event(event):
            return "new_map"
        key = None
        if event.type == pg.KEYDOWN:
            key = event.key
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            key = next((k for k, rect in self.choices.items() if rect.collidepoint(event.pos)), None)
        if key in self.choices:
            if self.run.select(key):
                self.refresh()
                return "method_changed"
            return None
        return super().handle_event(event)

    def draw(self, surface):
        super().draw(surface)
        x = self.rect.x
        self.prev_map.draw(surface)
        self.next_map.draw(surface)
        label = self.small_font.render(self.map_label, True, self.ACTIVE)
        surface.blit(label, label.get_rect(center=(x + 230, 72)))
        if self.map_seed is not None:
            self.new_map.draw(surface)
            self.draw_text(surface, f"Seed: {self.map_seed}", x + 20, 202)
        else:
            self.draw_text(surface, "Fixed map", x + 200, 168,
                           color=self.secondary_color)
        pg.draw.rect(surface, self.DARK, self.bar)
        pg.draw.line(surface, (73, 94, 114), self.bar.topleft, self.bar.topright)
        for text, x in [("PATHFINDER", 16), ("EXPLORATION", self.split+10)]:
            surface.blit(self.label_font.render(text, True, (179, 201, 221)),
                         (x, self.bar.y+9))
        hint = self.label_font.render("Switching restarts this map", True, (179, 201, 221))
        surface.blit(hint, (self.bar.right-16-hint.get_width(), self.bar.y+9))
        mouse = pg.mouse.get_pos()
        for key, shortcut, name in PLANNERS + STRATEGIES:
            rect = self.choices[key]
            active = key in (self.run.algorithm_key, self.run.policy_key)
            color = self.ACTIVE if active else self.BASE
            if rect.collidepoint(mouse):
                color = (136, 242, 211) if active else (61, 85, 109)
            pg.draw.rect(surface, color, rect, border_radius=8)
            fg = self.DARK if active else self.LIGHT
            badge = pg.Rect(rect.x+8, rect.y+8, 23, 23)
            pg.draw.rect(surface, (177, 251, 227) if active else self.DARK,
                         badge, border_radius=5)
            letter = self.key_font.render(shortcut, True, fg)
            surface.blit(letter, letter.get_rect(center=badge.center))
            title = self.choice_font.render(name, True, fg)
            surface.blit(title, title.get_rect(center=(rect.centerx+13, rect.centery)))
