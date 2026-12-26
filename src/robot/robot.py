UNKNOWN = -1
FREE = 0
OBSTACLE = 1


class Robot:

    def __init__(self, start, goal, rows, cols):

        self.start = start
        self.goal = goal

        self.rows = rows
        self.cols = cols

        self.reset()

    def reset(self):

        self.position = self.start

        self.distance = 0

        self.traveled_path = [self.start]
        self.planned_path = []

        self.known_map = [
            [UNKNOWN for _ in range(self.cols)]
            for _ in range(self.rows)
        ]

        row, col = self.position

        self.known_map[row][col] = FREE

    def is_valid_position(self, position):

        row, col = position

        return (
            0 <= row < self.rows
            and 0 <= col < self.cols
        )

    def reached_goal(self):

        return self.position == self.goal

    def move(self, new_position):

        if not self.is_valid_position(new_position):
            return False

        current_row, current_col = self.position

        new_row, new_col = new_position

        distance = (
            abs(new_row - current_row)
            + abs(new_col - current_col)
        )

        if distance != 1:
            return False

        if self.known_map[new_row][new_col] != FREE:
            return False

        self.position = new_position

        self.traveled_path.append(new_position)

        self.distance += 1

        return True