"""Run from the root with python run_benchmark.py [--with-bfs] [--repeats N]."""

import argparse
from datetime import datetime
from pathlib import Path

from src.algorithms.astar import astar
from src.environment.benchmark_maps import scenarios
from src.evaluation.benchmark import benchmark, save_csv, summarize_repeats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-bfs", action="store_true",
                        help="Run the team's BFS search alongside A*.")
    parser.add_argument("--repeats", type=int, default=1,
                        help="Timed runs per case. Report the median of each time metric.")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be a positive integer")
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

    samples = []
    for trial in range(1, args.repeats + 1):
        for row in benchmark(scenarios(), algorithms):
            samples.append({**row, "trial": trial})
    rows = summarize_repeats(samples, args.repeats)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = Path(__file__).resolve().parent / "results" / f"benchmark_{stamp}.csv"
    if args.repeats > 1:
        raw = output.parent / "repeats" / output.name
        save_csv(samples, raw)
        print(f"Saved {len(samples)} raw trials to {raw}")
    save_csv(rows, output)

    for name, policy in sorted({(x["algorithm"], x["policy"]) for x in rows}):
        group = [x for x in rows if x["algorithm"] == name and x["policy"] == policy]
        wins = sum(x["success"] for x in group)
        print(f"{name:6}  {policy:18}  success={wins}/{len(group)}")
    print(f"Saved {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
