from enum import Enum

from src.config import DEFAULT_CONFIG
from src.environment.grid import Grid
from src.robot.robot import Robot
from src.robot.sensor import Sensor
from src.robot.replanning import Replanner
from src.algorithms.astar import astar

class SimulationStatus(Enum):

    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    SUCCESS = "SUCCESS"
    UNREACHABLE = "UNREACHABLE"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"


class Simulation:

    def __init__(
        self,
        grid: Grid,
        algorithm=astar,
        max_steps: int = DEFAULT_CONFIG.MAX_STEPS
    ):

        if max_steps < 1:
            raise ValueError("Max steps must be positive.")

        self.grid = grid

        self.max_steps = max_steps

        self.robot = Robot(
            start=grid.start,
            goal=grid.goal,
            rows=grid.rows,
            cols=grid.cols
        )

        self.sensor = Sensor()

        self.planner = Replanner(algorithm)

        self.status = SimulationStatus.READY
    def start(self):

        if self.status in (
            SimulationStatus.READY,
            SimulationStatus.PAUSED
        ):
            self.status = SimulationStatus.RUNNING

    def pause(self):

        if self.status == SimulationStatus.RUNNING:
            self.status = SimulationStatus.PAUSED

    def reset(self):

        self.robot.reset()

        self.planner.reset()

        self.status = SimulationStatus.READY

    def is_finished(self) -> bool:

        return self.status in (
            SimulationStatus.SUCCESS,
            SimulationStatus.UNREACHABLE,
            SimulationStatus.BUDGET_EXHAUSTED
        )

    def step(self):

        if self.status != SimulationStatus.RUNNING:
            return

        if self.robot.reached_goal():
            self.status = SimulationStatus.SUCCESS
            return

        if self.robot.distance >= self.max_steps:
            self.status = SimulationStatus.BUDGET_EXHAUSTED
            return

        self.sensor.scan(self.robot, self.grid)

        if not self.robot.planned_path:

            found = self.planner.plan(self.robot)

            if not found:
                self.status = SimulationStatus.UNREACHABLE
                return

        elif not self.planner.is_path_valid(self.robot):

            found = self.planner.replan(self.robot)

            if not found:
                self.status = SimulationStatus.UNREACHABLE
                return

        next_position = self.robot.planned_path[0]

        moved = self.robot.move(next_position)

        if not moved:
            raise RuntimeError("Invalid planned movement.")

        self.robot.planned_path.pop(0)

        self.sensor.scan(self.robot, self.grid)

        if self.robot.reached_goal():
            self.status = SimulationStatus.SUCCESS

        elif self.robot.distance >= self.max_steps:
            self.status = SimulationStatus.BUDGET_EXHAUSTED
            