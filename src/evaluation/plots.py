"""Analyze one benchmark CSV. Run: python -m src.evaluation.plots results/benchmark_....csv"""

import argparse
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

GROUP = ["algorithm", "policy"]
NAMES = {"OPTIMISTIC": "Optimistic", "NEAREST_FRONTIER": "Nearest frontier",
         "SMART_FRONTIER": "Smart frontier"}
COLORS = {"OPTIMISTIC": "#2463AC", "NEAREST_FRONTIER": "#BD5624", "SMART_FRONTIER": "#00816F"}
METRICS = {
    "distance": ("Distance", "moves"),
    "expanded_nodes": ("Planner expansions", "nodes"),
    "replanning_count": ("Obstacle replans", "attempts"),
    "simulation_time_ms": ("Simulation time", "ms"),
    "planning_time_ms": ("Planner time", "ms"),
    "frontier_selections": ("Frontier selections", "targets"),
}


def summarize(data):
    """Count every trial for success, then compare costs on common successes."""
    required = set(GROUP + ["map_id", "status"] + list(METRICS))
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    if data.empty or data[GROUP + ["map_id", "status"]].isna().any().any():
        raise ValueError("Missing trial identifiers or status.")
    if data.duplicated(GROUP + ["map_id"]).any():
        raise ValueError("Expected one trial per map, algorithm and policy.")
    if not data["status"].isin(["SUCCESS", "UNREACHABLE", "BUDGET_EXHAUSTED"]).all():
        raise ValueError("The benchmark contains unfinished or unknown statuses.")
    if data[list(METRICS)].isna().any().any() or (data[list(METRICS)] < 0).any().any():
        raise ValueError("Metrics must be present and non-negative.")
    data = data.assign(won=data["status"].eq("SUCCESS"))
    summary = data.groupby(GROUP)["won"].agg(runs="size", successes="sum")
    if not summary["runs"].eq(data["map_id"].nunique()).all():
        raise ValueError("Each method must run on exactly the same maps.")
    summary["success_pct"] = 100 * summary["successes"] / summary["runs"]

    # Every method must reach the goal on a map before its costs are compared.
    shared = data.groupby("map_id")["won"].transform("all")
    paired = data.loc[shared]
    summary["shared_maps"] = paired["map_id"].nunique()
    means = paired.groupby(GROUP)[list(METRICS)].mean().add_prefix("mean_")
    if "repeats" in data.columns:
        if data["repeats"].nunique() != 1 or data["repeats"].isna().any():
            raise ValueError("Expected the same repeat count across all methods.")
        summary["repeats_per_case"] = int(data["repeats"].iloc[0])
    return summary.join(means).reset_index(), paired


def draw(summary, paired, destination):
    groups = list(zip(summary.algorithm, summary.policy))
    labels = [f"{'A*' if a == 'ASTAR' else a} / {NAMES.get(p, p)}" for a, p in groups]
    colors = [COLORS.get(p, "#445467") for _, p in groups]
    n = len(groups)
    count = int(summary.shared_maps.iloc[0])

    def bar(ax, values, title, unit, decimals=1):
        bars = ax.barh(range(n), values, height=0.56, color=colors)
        ax.set_yticks(range(n), labels, fontsize=9)
        ax.set_title(title, fontsize=13, weight="bold", loc="left", color="#16324A", pad=10)
        ax.invert_yaxis()
        ax.set_xlim(0, max(max(values), 0.00001) * 1.36)
        ax.bar_label(bars, labels=[f"{v:.{decimals}f} {unit}" for v in values], padding=5, fontsize=9)
        ax.spines[:].set_visible(False)
        ax.tick_params(left=False, bottom=False, labelbottom=False)

    fig = Figure(figsize=(14, 4+n*1.35), layout="constrained")
    fig.suptitle("Robot explorer   /   Results by strategy", fontsize=18, weight="bold")
    axes = fig.subplots(2, 2).flat
    bar(axes[0], summary.success_pct, f"Success on all {int(summary.runs.iloc[0])} maps", "%")
    if count:
        for i, key in enumerate(["distance", "expanded_nodes", "simulation_time_ms"], 1):
            title, unit = METRICS[key]
            if key == "simulation_time_ms" and "repeats_per_case" in summary:
                repeat_count = summary.repeats_per_case.iloc[0]
                if repeat_count > 1:
                    title = f"Time (median of {repeat_count})"
            bar(axes[i], summary["mean_"+key], f"{title}  ·  mean on {count} shared successes",
                unit, 3 if key.endswith("_ms") else 1)
    else:
        for i in [1, 2, 3]:
            axes[i].set_axis_off()
        axes[1].text(0, .5, "No maps were solved by every method.")
    fig.savefig(destination / "overview.png", dpi=180)
    if not count:
        return

    distances = paired.pivot(index="map_id", columns=GROUP, values="distance")
    fig = Figure(figsize=(12, max(5, 2+count*.52)), layout="constrained")
    ax = fig.subplots()
    for i, group in enumerate(groups):
        y = [j + (i-(n-1)/2)*.78/n for j in range(count)]
        ax.barh(y, distances[group], height=.71/n, color=colors[i], label=labels[i],
                hatch="//" if group[0]=="BFS" else None, edgecolor="white", linewidth=.3)
    ax.set_yticks(range(count), distances.index)
    ax.invert_yaxis()
    ax.set_title("Moves to reach the goal on shared successful maps", loc="left", weight="bold")
    ax.set_xlabel("Moves")
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color="#DCE3EB")
    ax.set_axisbelow(True)
    ax.legend(loc="center left", bbox_to_anchor=(1, .5), frameon=False)
    fig.savefig(destination / "distance_by_map.png", dpi=180)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    data = pd.read_csv(args.csv, encoding="utf-8-sig")
    summary, paired = summarize(data)
    folder = args.csv.parent / "charts" / args.csv.stem
    folder.mkdir(parents=True, exist_ok=True)
    summary.to_csv(folder / "summary.csv", index=False, encoding="utf-8-sig")
    draw(summary, paired, folder)
    print(summary[GROUP + ["success_pct","shared_maps","mean_distance","mean_simulation_time_ms"]].round(3).to_string(index=False))
    print("Non-successful cases:")
    print(data.loc[data.status.ne("SUCCESS"), ["map_id", *GROUP, "status"]].to_string(index=False))
    print("Saved to", folder)


if __name__ == "__main__":
    main()
