from src.config import Config, DEFAULT_CONFIG
from src.environment.grid import Grid
from src.environment.map_generator import MapGenerator


class ScenarioManager:
    DENSITIES = {
        "easy": 0.10,
        "medium": 0.20,
        "hard": 0.30
    }
    @staticmethod
    def open_map() -> Grid:

        return Grid(
            rows=12,
            cols=12,
            start=(0, 0),
            goal=(11, 11)
        )

    @staticmethod
    def hidden_obstacle() -> Grid:

        grid = Grid(
            rows=12,
            cols=12,
            start=(0, 0),
            goal=(0, 11)
        )

        grid.set_obstacle((0, 2))

        return grid

    @staticmethod
    def sealed_goal() -> Grid:

        grid = Grid(
            rows=12,
            cols=12,
            start=(0, 0),
            goal=(11, 11)
        )

        grid.set_obstacle((10, 11))
        grid.set_obstacle((11, 10))

        return grid

    @staticmethod
    def wall() -> Grid:

        grid = Grid(
            rows=15,
            cols=15,
            start=(0, 0),
            goal=(0, 14)
        )

        for row in range(13):

            grid.set_obstacle((row, 7))

        return grid

    @staticmethod
    def zigzag() -> Grid:

        grid = Grid(
            rows=20,
            cols=20
        )

        walls = [
            (4, 17),
            (9, 2),
            (14, 17)
        ]

        for col, gap in walls:

            for row in range(grid.rows):

                if row != gap:

                    grid.set_obstacle((row, col))

        return grid



    @classmethod
    def create(
        cls,
        name: str,
        seed: int | None = DEFAULT_CONFIG.RANDOM_SEED
    ) -> Grid:

        if name in cls.DENSITIES:

            config = Config(
                GRID_ROWS=20,
                GRID_COLS=20,
                OBSTACLE_DENSITY=cls.DENSITIES[name],
                MIN_OBSTACLE_DISTANCE=0,
                RANDOM_SEED=seed
            )

            return MapGenerator(config).generate()

        fixed = {
            "open": cls.open_map,
            "hidden": cls.hidden_obstacle,
            "sealed": cls.sealed_goal,
            "wall": cls.wall,
            "zigzag": cls.zigzag
        }

        if name not in fixed:

            raise ValueError(
                f"Unknown scenario: {name}"
            )

        return fixed[name]()