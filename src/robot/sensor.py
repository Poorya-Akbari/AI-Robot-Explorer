from .robot import UNKNOWN


class Sensor:

    def __init__(self):

        self.directions = [
            (-1, 0),     # Up
            (1, 0),      # Down
            (0, -1),     # Left
            (0, 1)       # Right
        ]
    def scan(self, robot, real_map):

        row, col = robot.position

        discovered = []

        for dr, dc in self.directions:

            new_row = row + dr
            new_col = col + dc

            position = (new_row, new_col)

            if not robot.is_valid_position(position):
                continue

            if robot.known_map[new_row][new_col] == UNKNOWN:

                robot.known_map[new_row][new_col] = (
                    real_map[new_row][new_col]
                )

                discovered.append(position)

        return discovered    
    