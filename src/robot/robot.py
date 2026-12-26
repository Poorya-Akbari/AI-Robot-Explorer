UNKNOWN = -1
FREE = 0
OBSTACLE = 1


class Robot:

    def __init__(self, start, goal, rows, cols):

        self.start = start
        self.position = start
        self.goal = goal

        self.rows = rows
        self.cols = cols

        self.distance = 0

        self.known_map = [
            [UNKNOWN for _ in range(cols)]
            for _ in range(rows)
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

if __name__ == "__main__":

    robot = Robot((2, 3), (4, 4), 5, 5)

    print("Position Validation:")

    print(robot.is_valid_position((0, 0)))
    print(robot.is_valid_position((4, 4)))
    print(robot.is_valid_position((5, 2)))
    print(robot.is_valid_position((-1, 3)))
    print(robot.is_valid_position((2, 6)))

    print("Goal Check:")

    print(robot.reached_goal())

    robot.position = (4, 4)

    print(robot.reached_goal())