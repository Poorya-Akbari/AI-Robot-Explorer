
import random

from src.config import (
    DEFAULT_CONFIG,
    Config,
)
from src.environment.grid import Grid


class MapGenerator:
    """Generates random obstacle layouts for the environment."""

    def __init__(self, config: Config = DEFAULT_CONFIG):
        self.config = config
        self.random = random.Random(config.RANDOM_SEED)

    def generate(self) -> Grid:
        """Generate a random grid with obstacles."""

        grid = Grid(
            rows=self.config.GRID_ROWS,
            cols=self.config.GRID_COLS,
        )

        total_cells = grid.rows * grid.cols
        available_cells = total_cells - 2

        obstacle_count = int(
            total_cells * self.config.OBSTACLE_DENSITY
        )

        obstacle_count = min(obstacle_count, available_cells)

        candidates = [
            (row, col)
            for row in range(grid.rows)
            for col in range(grid.cols)
            if (row, col) not in (grid.start, grid.goal)
        ]

        self.random.shuffle(candidates)

        placed_obstacles = []

        for position in candidates:
            if len(placed_obstacles) >= obstacle_count:
                break

            if self._has_nearby_obstacle(
                position,
                placed_obstacles,
            ):
                continue

            grid.set_obstacle(position)
            placed_obstacles.append(position)

        return grid

    def _has_nearby_obstacle(
        self,
        position: tuple[int, int],
        obstacles: list[tuple[int, int]],
    ) -> bool:
        """Check minimum Manhattan distance from existing obstacles."""

        min_distance = self.config.MIN_OBSTACLE_DISTANCE

        if min_distance <= 0:
            return False

        row, col = position

        for obstacle_row, obstacle_col in obstacles:
            distance = (
                abs(row - obstacle_row)
                + abs(col - obstacle_col)
            )

            if distance <= min_distance:
                return True

        return False
