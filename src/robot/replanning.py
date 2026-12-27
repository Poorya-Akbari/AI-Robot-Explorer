from src.config import OBSTACLE

from src.robot.robot import Robot

from src.algorithms.astar import astar


class Replanner:

    def __init__(self, algorithm=astar):
        self.algorithm = algorithm

        self.reset()

        self.replanning_count = 0

        self.total_expanded_nodes = 0

        self.total_execution_time = 0.0

    def is_path_valid(self, robot: Robot) -> bool:

        if not robot.planned_path:
            return False

        previous = robot.position

        for position in robot.planned_path:

            if not robot.is_valid_position(position):
                return False

            row, col = position

            if robot.known_map[row][col] == OBSTACLE:
                return False

            distance = (
                abs(previous[0] - row)
                + abs(previous[1] - col)
            )

            if distance != 1:
                return False

            previous = position

        return True
    def plan(
        self,
        robot: Robot,
        target: tuple[int, int] | None = None
    ) -> bool:

        if target is None:
            target = robot.goal

        result = self.algorithm(
            robot.known_map,
            robot.position,
            target
        )

        self.total_expanded_nodes += result["expanded_nodes"]

        self.total_execution_time += result["execution_time"]

        if not result["found"]:
            robot.planned_path = []
            return False

        robot.planned_path = result["path"][1:]

        return True
    
    def replan(
        self,
        robot: Robot,
        target: tuple[int, int] | None = None
    ) -> bool:

        self.replanning_count += 1

        return self.plan(robot, target)


    def reset(self):

        self.replanning_count = 0

        self.total_expanded_nodes = 0

        self.total_execution_time = 0.0