from src.config import UNKNOWN
from src.environment.grid import Grid
from src.robot.robot import Robot


class Sensor:
    def __init__(self):
        self.directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def scan(self, robot: Robot, real_map: Grid) -> list[tuple[int, int]]:
        """Observe unseen adjacent cells, including obstacles, on a static grid."""
        row, col = robot.position
        discovered = []

        # Grid.get_neighbors() omits obstacles, which the sensor must detect.
        for dr, dc in self.directions:
            new_row, new_col = row + dr, col + dc
            position = (new_row, new_col)

            if not real_map.is_valid_position(position):
                continue

            if robot.known_map[new_row][new_col] == UNKNOWN:
                robot.known_map[new_row][new_col] = real_map.get_cell(position)
                discovered.append(position)

        return discovered
