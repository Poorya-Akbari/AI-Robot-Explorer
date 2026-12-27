from collections import deque
from src.config import FREE, UNKNOWN
from src.algorithms.heuristic import manhattan_distance


class Explorer:

    def __init__(
        self,
        alpha: float = 1.0,
        beta: float = 1.0,
        gamma: float = 2.0
    ):

        if alpha < 0 or beta < 0 or gamma < 0:
            raise ValueError(
                "Exploration weights cannot be negative."
            )

        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma

        self.directions = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1)
        ]


    def count_unknown_neighbors(
        self,
        known_map: list[list[int]],
        position: tuple[int, int]
    ) -> int:

        rows = len(known_map)
        cols = len(known_map[0])

        row, col = position

        count = 0

        for dr, dc in self.directions:

            new_row = row + dr
            new_col = col + dc

            if not (0 <= new_row < rows and 0 <= new_col < cols):
                continue

            if known_map[new_row][new_col] == UNKNOWN:

                count += 1

        return count

    def is_frontier(
        self,
        known_map: list[list[int]],
        position: tuple[int, int]
    ) -> bool:

        row, col = position

        if known_map[row][col] != FREE:
            return False

        unknown_count = self.count_unknown_neighbors(
            known_map,
            position
        )

        return unknown_count > 0

    def find_frontiers(
        self,
        known_map: list[list[int]]
    ) -> list[tuple[int, int]]:

        rows = len(known_map)
        cols = len(known_map[0])

        frontiers = []

        for row in range(rows):

            for col in range(cols):

                position = (row, col)

                if self.is_frontier(known_map, position):

                    frontiers.append(position)

        return frontiers

    def calculate_distances(
        self,
        known_map: list[list[int]],
        start: tuple[int, int]
    ) -> dict:

        rows = len(known_map)
        cols = len(known_map[0])

        queue = deque([start])

        distances = {
            start: 0
        }

        while queue:

            current = queue.popleft()

            row, col = current

            for dr, dc in self.directions:

                new_row = row + dr
                new_col = col + dc

                neighbor = (new_row, new_col)

                if not (
                    0 <= new_row < rows
                    and 0 <= new_col < cols
                ):
                    continue

                if known_map[new_row][new_col] != FREE:
                    continue

                if neighbor in distances:
                    continue

                distances[neighbor] = distances[current] + 1

                queue.append(neighbor)

        return distances

    def select_nearest_frontier(
        self,
        known_map: list[list[int]],
        position: tuple[int, int]
    ) -> tuple[int, int] | None:

        frontiers = self.find_frontiers(known_map)

        distances = self.calculate_distances(
            known_map,
            position
        )

        reachable_frontiers = []

        for frontier in frontiers:

            if frontier == position:
                continue

            if frontier in distances:
                reachable_frontiers.append(frontier)

        if not reachable_frontiers:
            return None

        nearest = min(
            reachable_frontiers,
            key=lambda cell: distances[cell]
        )

        return nearest

    def calculate_score(
        self,
        robot_distance: int,
        goal_distance: int,
        unknown_count: int
    ) -> float:

        score = (
            self.alpha * robot_distance
            + self.beta * goal_distance
            - self.gamma * unknown_count
        )

        return score

    def select_best_frontier(
        self,
        known_map: list[list[int]],
        position: tuple[int, int],
        goal: tuple[int, int]
    ) -> tuple[int, int] | None:

        frontiers = self.find_frontiers(known_map)

        distances = self.calculate_distances(
            known_map,
            position
        )

        candidates = []

        for frontier in frontiers:

            if frontier == position:
                continue

            if frontier not in distances:
                continue

            robot_distance = distances[frontier]

            goal_distance = manhattan_distance(
                frontier,
                goal
            )

            unknown_count = self.count_unknown_neighbors(
                known_map,
                frontier
            )

            score = self.calculate_score(
                robot_distance,
                goal_distance,
                unknown_count
            )

            candidates.append(
                (score, robot_distance, frontier)
            )

        if not candidates:
            return None

        best_candidate = min(candidates)

        return best_candidate[2]