from src.algorithms.astar import astar
from src.algorithms.bfs import BFS
from src.config import FREE, OBSTACLE


def test_expanded_nodes_consistency():

    grid = [
        [FREE, FREE],
        [OBSTACLE, OBSTACLE]
    ]

    start = (0, 0)
    goal = (0, 1)

    astar_result = astar(grid, start, goal)
    bfs_result = BFS().search(grid, start, goal)

    print("A* Expanded:", astar_result["expanded_nodes"])
    print("BFS Expanded:", bfs_result["expanded_nodes"])

    assert astar_result["found"] is True
    assert bfs_result["found"] is True

    assert astar_result["expanded_nodes"] == 1
    assert bfs_result["expanded_nodes"] == 1