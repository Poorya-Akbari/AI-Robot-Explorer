import heapq
import time

from src.config import OBSTACLE, DEFAULT_CONFIG
from src.algorithms.heuristic import manhattan_distance



def get_neighbors(
    grid: list[list[int]],
    position: tuple[int, int]
) -> list[tuple[int, int]]:

    rows = len(grid)
    cols = len(grid[0])

    row, col = position

    directions = [
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1)
    ]

    neighbors = []

    for dr, dc in directions:

        new_row = row + dr
        new_col = col + dc

        if not (0 <= new_row < rows and 0 <= new_col < cols):
            continue

        if grid[new_row][new_col] == OBSTACLE:
            continue

        neighbors.append((new_row, new_col))

    return neighbors


def reconstruct_path(
    came_from: dict,
    start: tuple[int, int],
    goal: tuple[int, int]
) -> list[tuple[int, int]]:

    current = goal

    path = [current]

    visited = {current}

    while current != start:

        if current not in came_from:
            return []

        current = came_from[current]

        if current in visited:
            return []

        visited.add(current)

        path.append(current)

    path.reverse()

    return path


def astar(
    grid: list[list[int]],
    start: tuple[int, int],
    goal: tuple[int, int],
    move_cost: float = DEFAULT_CONFIG.MOVE_COST
) -> dict:

    start_time = time.perf_counter()

    open_set = []
    closed_set = set()

    came_from = {}

    g_score = {start: 0.0}

    expanded_nodes = 0

    h_score = manhattan_distance(start, goal) * move_cost

    heapq.heappush(
        open_set,
        (h_score, h_score, start)
    )
    while open_set:

        _, _, current = heapq.heappop(open_set)

        if current in closed_set:
            continue

        if current == goal:

            path = reconstruct_path(
                came_from,
                start,
                goal
            )

            return {
                "path": path,
                "cost": g_score[current],
                "expanded_nodes": expanded_nodes,
                "execution_time": time.perf_counter() - start_time,
                "found": True
            }

        closed_set.add(current)

        expanded_nodes += 1

        for neighbor in get_neighbors(grid, current):

            if neighbor in closed_set:
                continue

            tentative_g = g_score[current] + move_cost

            if tentative_g < g_score.get(neighbor, float("inf")):

                came_from[neighbor] = current

                g_score[neighbor] = tentative_g

                h_score = (
                    manhattan_distance(neighbor, goal)
                    * move_cost
                )

                f_score = tentative_g + h_score

                heapq.heappush(
                    open_set,
                    (f_score, h_score, neighbor)
                )
    return {
        "path": [],
        "cost": float("inf"),
        "expanded_nodes": expanded_nodes,
        "execution_time": time.perf_counter() - start_time,
        "found": False
    }