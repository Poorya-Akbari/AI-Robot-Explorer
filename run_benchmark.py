"""Run from the root with python run_benchmark.py [--with-bfs]."""

import argparse
from datetime import datetime
from pathlib import Path
from random import Random

from src.algorithms.astar import astar
from src.environment.grid import Grid
from src.evaluation.benchmark import benchmark, save_csv


def scenarios():
    """Ten deterministic lab maps. The last map has an isolated goal."""
    yield "01_open", None, Grid(12, 12)

    hidden = Grid(12, 12, start=(0, 0), goal=(0, 11))
    hidden.set_obstacle((0, 2))
    yield "02_hidden", None, hidden

    wall = Grid(15, 15, start=(0, 0), goal=(0, 14))
    for row in range(13):
        wall.set_obstacle((row, 7))
    yield "03_wall", None, wall

    zigzag = Grid(20, 20)
    for col, gap in [(4, 17), (9, 2), (14, 17)]:
        for row in range(20):
            if row != gap:
                zigzag.set_obstacle((row, col))
    yield "04_zigzag", None, zigzag

    for index, (size, density, seed) in enumerate([
        (12, 0.10, 42), (15, 0.15, 71), (15, 0.20, 101),
        (20, 0.20, 123), (20, 0.25, 2026),
    ], start=5):
        grid = Grid(size, size)
        rng = Random(seed)
        for r in range(size):
            for c in range(size):
                if (r, c) not in (grid.start, grid.goal) and rng.random() < density:
                    grid.set_obstacle((r, c))
        yield f"{index:02d}_random", seed, grid

    sealed = Grid(12, 12)
    sealed.set_obstacle((10, 11))
    sealed.set_obstacle((11, 10))
    yield "10_sealed", None, sealed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-bfs", action="store_true",
                        help="Run the team's BFS search alongside A*.")
    args = parser.parse_args()
    algorithms = [astar]
    if args.with_bfs:
        try:
            from src.algorithms.bfs import BFS
        except ImportError as exc:
            parser.error(f"Cannot import the team's BFS: {exc}")

        # Metrics uses the function name as the algorithm label.
        def bfs(grid, start, goal):
            return BFS().search(grid, start, goal)

        algorithms.append(bfs)

    rows = benchmark(scenarios(), algorithms)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = Path(__file__).resolve().parent / "results" / f"benchmark_{stamp}.csv"
    save_csv(rows, output)

    for name, policy in sorted({(x["algorithm"], x["policy"]) for x in rows}):
        group = [x for x in rows if x["algorithm"] == name and x["policy"] == policy]
        wins = sum(x["success"] for x in group)
        print(f"{name:6}  {policy:18}  success={wins}/{len(group)}")
    print(f"Saved {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
