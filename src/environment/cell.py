
from dataclasses import dataclass
from enum import Enum


class CellType(Enum):
    """Defines the possible types of a grid cell."""

    EMPTY = "empty"
    OBSTACLE = "obstacle"
    START = "start"
    GOAL = "goal"
    UNKNOWN = "unknown"


@dataclass
class Cell:
    """Represents a single cell in the exploration grid."""

    row: int
    col: int
    cell_type: CellType = CellType.EMPTY
    traversal_cost: float = 1.0
    is_explored: bool = False

    def __post_init__(self) -> None:
        """Validate cell properties after initialization."""

        if self.row < 0 or self.col < 0:
            raise ValueError("Cell coordinates cannot be negative.")

        if self.traversal_cost <= 0:
            raise ValueError("Traversal cost must be positive.")

    @property
    def position(self) -> tuple[int, int]:
        """Return the cell coordinates."""
        return self.row, self.col

    @property
    def is_obstacle(self) -> bool:
        """Check whether the cell is an obstacle."""
        return self.cell_type == CellType.OBSTACLE

    @property
    def is_walkable(self) -> bool:
        """Check whether the cell can be traversed."""
        return not self.is_obstacle

    def set_type(self, cell_type: CellType) -> None:
        """Change the cell type."""
        self.cell_type = cell_type

    def mark_explored(self) -> None:
        """Mark the cell as explored."""
        self.is_explored = True

    def __repr__(self) -> str:
        return (
            f"Cell(position={self.position}, "
            f"type={self.cell_type.value}, "
            f"explored={self.is_explored})"
        )
