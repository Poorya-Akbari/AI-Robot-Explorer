from enum import Enum

from src.algorithms.astar import astar
from src.config import DEFAULT_CONFIG, FREE
from src.environment.grid import Grid
from src.robot.exploration import Explorer
from src.robot.replanning import Replanner
from src.robot.robot import Robot
from src.robot.sensor import Sensor


class SimulationStatus(Enum):
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    SUCCESS = "SUCCESS"
    UNREACHABLE = "UNREACHABLE"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"


class ExplorationPolicy(Enum):
    OPTIMISTIC = "OPTIMISTIC"
    NEAREST_FRONTIER = "NEAREST_FRONTIER"
    SMART_FRONTIER = "SMART_FRONTIER"


class Simulation:
    def __init__(
        self,
        grid: Grid,
        algorithm=astar,
        max_steps: int = DEFAULT_CONFIG.MAX_STEPS,
        policy=ExplorationPolicy.OPTIMISTIC,
        explorer=None,
    ):
        if max_steps < 1:
            raise ValueError("Max steps must be positive.")
        self.grid = grid
        self.max_steps = max_steps
        self.policy = ExplorationPolicy(policy)
        self.explorer = explorer if explorer is not None else Explorer()
        self.robot = Robot(grid.start, grid.goal, grid.rows, grid.cols)
        self.sensor = Sensor()
        self.planner = Replanner(algorithm)
        self.status = SimulationStatus.READY
        self.current_target = None
        self.frontier_selections = 0

    def start(self):
        if self.status in (SimulationStatus.READY, SimulationStatus.PAUSED):
            self.status = SimulationStatus.RUNNING

    def pause(self):
        if self.status == SimulationStatus.RUNNING:
            self.status = SimulationStatus.PAUSED

    def reset(self):
        self.robot.reset()
        self.planner.reset()
        self.current_target = None
        self.frontier_selections = 0
        self.status = SimulationStatus.READY

    def is_finished(self) -> bool:
        return self.status in (
            SimulationStatus.SUCCESS,
            SimulationStatus.UNREACHABLE,
            SimulationStatus.BUDGET_EXHAUSTED,
        )

    def _choose_target(self):
        robot = self.robot
        if self.policy == ExplorationPolicy.OPTIMISTIC:
            return robot.goal

        # A visible goal takes priority when connected by known free cells.
        known = robot.known_map
        row, col = robot.goal
        if known[row][col] == FREE:
            distances = self.explorer.calculate_distances(known, robot.position)
            if robot.goal in distances:
                return robot.goal

        # Keep a viable target until it is reached or no longer a frontier.
        if (robot.planned_path and self.current_target is not None
                and self.explorer.is_frontier(known, self.current_target)):
            return self.current_target

        if self.policy == ExplorationPolicy.NEAREST_FRONTIER:
            return self.explorer.select_nearest_frontier(known, robot.position)
        return self.explorer.select_best_frontier(known, robot.position, robot.goal)

    def _prepare_path(self) -> bool:
        robot = self.robot
        target = self._choose_target()
        if target is None:
            self.current_target = None
            robot.planned_path = []
            return False

        same_target = target == self.current_target
        if same_target and self.planner.is_path_valid(robot):
            return True

        # A new target starts a new plan. Only invalidated routes to the
        # same target count as obstacle-driven replanning.
        blocked = same_target and bool(robot.planned_path)
        self.current_target = target
        known_only = self.policy != ExplorationPolicy.OPTIMISTIC
        if blocked:
            return self.planner.replan(robot, target, known_only=known_only)

        if target != robot.goal:
            self.frontier_selections += 1
        return self.planner.plan(robot, target, known_only=known_only)

    def _check_end(self):
        if self.robot.reached_goal():
            self.status = SimulationStatus.SUCCESS
        elif self.robot.distance >= self.max_steps:
            self.status = SimulationStatus.BUDGET_EXHAUSTED

    def step(self):
        """Advance at most one cell while running."""
        if self.status != SimulationStatus.RUNNING:
            return
        self._check_end()
        if self.is_finished():
            return

        self.sensor.scan(self.robot, self.grid)
        if not self._prepare_path():
            self.status = SimulationStatus.UNREACHABLE
            return

        if not self.robot.move(self.robot.planned_path[0]):
            raise RuntimeError("Invalid planned movement.")
        self.robot.planned_path.pop(0)
        self.sensor.scan(self.robot, self.grid)
        self._check_end()
