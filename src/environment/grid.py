
from src.config import (
    DEFAULT_CONFIG,
    FREE,
    OBSTACLE,
)


class Grid:
    """Manages the real environment and its grid map."""

    def __init__(
        self,
        rows: int = DEFAULT_CONFIG.GRID_ROWS,
        cols: int = DEFAULT_CONFIG.GRID_COLS,
        start: tuple[int, int] | None = None,
        goal: tuple[int, int] | None = None,
    ):
        if rows < 2 or cols < 2:
            raise ValueError("Grid dimensions must be at least 2x2.")

        self.rows = rows
        self.cols = cols

        # Create an empty real environment.
        self.grid = [
            [FREE for _ in range(cols)]
            for _ in range(rows)
        ]

        # Default start and goal positions.
        self.start = start if start is not None else (0, 0)
        self.goal = goal if goal is not None else (rows - 1, cols - 1)

        # Validate initial positions.
        if not self.is_valid_position(self.start):
            raise ValueError("Invalid start position.")

        if not self.is_valid_position(self.goal):
            raise ValueError("Invalid goal position.")

    def is_valid_position(self, position: tuple[int, int]) -> bool:
        """Check whether a position is inside the grid."""

        row, col = position

        return (
            0 <= row < self.rows
            and 0 <= col < self.cols
        )

    def is_obstacle(self, position: tuple[int, int]) -> bool:
        """Check whether a position contains an obstacle."""

        if not self.is_valid_position(position):
            return True

        row, col = position
        return self.grid[row][col] == OBSTACLE

    def get_cell(self, position: tuple[int, int]) -> int:
        """Return the state of a cell."""

        if not self.is_valid_position(position):
            raise ValueError("Position is outside the grid.")

        row, col = position
        return self.grid[row][col]

    def set_obstacle(self, position: tuple[int, int]) -> None:
        """Place an obstacle at a given position."""

        if not self.is_valid_position(position):
            raise ValueError("Position is outside the grid.")

        if position == self.start or position == self.goal:
            raise ValueError("Cannot place an obstacle on start or goal.")

        row, col = position
        self.grid[row][col] = OBSTACLE

    def remove_obstacle(self, position: tuple[int, int]) -> None:
        """Remove an obstacle from a given position."""

        if not self.is_valid_position(position):
            raise ValueError("Position is outside the grid.")

        row, col = position
        self.grid[row][col] = FREE

    def get_neighbors(
        self,
        position: tuple[int, int],
    ) -> list[tuple[int, int]]:
        """Return valid, walkable four-directional neighbors."""

        if not self.is_valid_position(position):
            return []

        row, col = position

        directions = [
            (-1, 0),  # Up
            (1, 0),   # Down
            (0, -1),  # Left
            (0, 1),   # Right
        ]

        neighbors = []

        for dr, dc in directions:
            neighbor = (row + dr, col + dc)

            if (
                self.is_valid_position(neighbor)
                and not self.is_obstacle(neighbor)
            ):
                neighbors.append(neighbor)

        return neighbors

    def reset(self) -> None:
        """Remove all obstacles and restore an empty grid."""

        self.grid = [
            [FREE for _ in range(self.cols)]
            for _ in range(self.rows)
        ]

    def __repr__(self) -> str:
        return (
            f"Grid(rows={self.rows}, "
            f"cols={self.cols}, "
            f"start={self.start}, "
            f"goal={self.goal})"
        )
