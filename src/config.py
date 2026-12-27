
from dataclasses import dataclass

# Cell states
UNKNOWN = -1
FREE = 0
OBSTACLE = 1


@dataclass
class Config:
    """Central configuration for the AI Robot Explorer project."""

    # Grid settings
    GRID_ROWS: int = 20
    GRID_COLS: int = 20

    # Map generation settings
    OBSTACLE_DENSITY: float = 0.20
    MIN_OBSTACLE_DISTANCE: int = 1

    # Movement settings
    MOVE_COST: float = 1.0

    # Sensor settings
    SENSOR_RANGE: int = 1

    # Simulation settings
    MAX_STEPS: int = 1000
    RANDOM_SEED: int | None = 42

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate configuration values."""

        if self.GRID_ROWS < 2 or self.GRID_COLS < 2:
            raise ValueError("Grid dimensions must be at least 2x2.")

        if not 0 <= self.OBSTACLE_DENSITY < 1:
            raise ValueError("Obstacle density must be between 0 and 1.")

        if self.MIN_OBSTACLE_DISTANCE < 0:
            raise ValueError("Minimum obstacle distance cannot be negative.")

        if self.MOVE_COST <= 0:
            raise ValueError("Movement cost must be positive.")

        if self.SENSOR_RANGE != 1:
            raise ValueError("Sensor range must be 1 based on the project architecture.")

        if self.MAX_STEPS < 1:
            raise ValueError("Maximum steps must be positive.")


# Default project configuration
DEFAULT_CONFIG = Config()
