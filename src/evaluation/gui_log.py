"""Write an independent CSV per interactive run, separate from benchmarks."""
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from src.config import DEFAULT_CONFIG, OBSTACLE
from src.evaluation.benchmark import save_csv
from src.evaluation.metrics import Metrics


def save_gui_run(directory, sim, scenario, seed, step_ms, reason):
    now = datetime.now(timezone.utc)
    grid = sim.grid
    row = {
        "ended_at_utc": now.isoformat(),
        "scenario": scenario,
        "seed": seed,
        "rows": grid.rows,
        "cols": grid.cols,
        "start": grid.start,
        "goal": grid.goal,
        "obstacles": sum(line.count(OBSTACLE) for line in grid.grid),
        "max_steps": sim.max_steps,
        "move_cost": DEFAULT_CONFIG.MOVE_COST,
        "sensor_range": DEFAULT_CONFIG.SENSOR_RANGE,
        **Metrics.get_summary(sim),
        "step_time_ms": step_ms,
        "end_reason": reason,
    }
    if not sim.is_finished():
        # A user interruption is not a failure to find a path.
        row.update(status="INTERRUPTED", success=None)
    name = f"run_{now:%Y%m%d_%H%M%S_%f}_{uuid4().hex[:8]}.csv"
    return save_csv([row], Path(directory) / name)
