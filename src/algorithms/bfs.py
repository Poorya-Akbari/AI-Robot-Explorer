
from collections import deque
from time import perf_counter

from src.config import UNKNOWN, FREE, OBSTACLE


class BFS:
    """Breadth-First Search for four-directional grid pathfinding."""

    DIRECTIONS = [
        (-1, 0),  # Up
        (1, 0),   # Down
        (0, -1),  # Left
        (0, 1),   # Right
    ]

    def search(
        self,
        known_map: list[list[int]],
        start: tuple[int, int],
        goal: tuple[int, int],
    ) -> dict:
        """Find the shortest path using BFS."""

        start_time = perf_counter()

        rows = len(known_map)

        if rows == 0:
            return self._result([], 0, start_time, False)

        cols = len(known_map[0])

        if cols == 0 or any(len(row) != cols for row in known_map):
            return self._result([], 0, start_time, False)

        if not self._is_valid(start, rows, cols):
            return self._result([], 0, start_time, False)

        if not self._is_valid(goal, rows, cols):
            return self._result([], 0, start_time, False)

        if known_map[start[0]][start[1]] == OBSTACLE:
            return self._result([], 0, start_time, False)

        if known_map[goal[0]][goal[1]] == OBSTACLE:
            return self._result([], 0, start_time, False)

        if start == goal:
            return self._result([start], 0, start_time, True)

        queue = deque([start])

        visited = {start}
        parent = {start: None}

        expanded_nodes = 0

        while queue:
            current = queue.popleft()

            if current == goal:
                path = self._reconstruct_path(parent, goal)

                return self._result(
                    path,
                    expanded_nodes,
                    start_time,
                    True,
                )

            expanded_nodes += 1

            row, col = current

            for dr, dc in self.DIRECTIONS:
                neighbor = (row + dr, col + dc)
                nr, nc = neighbor

                if not self._is_valid(neighbor, rows, cols):
                    continue

                if neighbor in visited:
                    continue

                cell = known_map[nr][nc]

                if cell == OBSTACLE:
                    continue

                if cell not in (FREE, UNKNOWN):
                    continue

                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

        return self._result([], expanded_nodes, start_time, False)

    @staticmethod
    def _is_valid(
        position: tuple[int, int],
        rows: int,
        cols: int,
    ) -> bool:
        row, col = position

        return 0 <= row < rows and 0 <= col < cols

    @staticmethod
    def _reconstruct_path(
        parent: dict,
        goal: tuple[int, int],
    ) -> list[tuple[int, int]]:
        path = []
        current = goal

        while current is not None:
            path.append(current)
            current = parent[current]

        path.reverse()
        return path

    @staticmethod
    def _result(
        path: list,
        expanded_nodes: int,
        start_time: float,
        found: bool,
    ) -> dict:
        return {
            "path": path,
            "expanded_nodes": expanded_nodes,
            "execution_time": perf_counter() - start_time,
            "found": found,
        }
