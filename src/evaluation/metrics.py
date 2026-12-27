from src.config import UNKNOWN, DEFAULT_CONFIG
from src.simulation import Simulation, SimulationStatus

class Metrics:

    @staticmethod
    def calculate_discovery(
        known_map: list[list[int]]
    ) -> float:

        total_cells = sum(
            len(row) for row in known_map
        )

        if total_cells == 0:
            return 0.0

        discovered_cells = 0

        for row in known_map:

            for cell in row:

                if cell != UNKNOWN:

                    discovered_cells += 1

        percentage = (
            discovered_cells / total_cells
        ) * 100

        return round(percentage, 2)

    @staticmethod


    def calculate_unique_cells(
        traveled_path: list[tuple[int, int]]
    ) -> int:

        return len(set(traveled_path))

    @staticmethod
    def calculate_revisited_cells(
        traveled_path: list[tuple[int, int]]
    ) -> int:

        total_visits = len(traveled_path)

        unique_visits = len(set(traveled_path))

        return total_visits - unique_visits

    @staticmethod
    def get_summary(
        simulation: Simulation,
        move_cost: float = DEFAULT_CONFIG.MOVE_COST
    ) -> dict:

        robot = simulation.robot

        planner = simulation.planner

        discovery = Metrics.calculate_discovery(
            robot.known_map
        )

        unique_cells = Metrics.calculate_unique_cells(
            robot.traveled_path
        )

        revisited_cells = Metrics.calculate_revisited_cells(
            robot.traveled_path
        )

        return {

            "algorithm": planner.algorithm.__name__.upper(),

            "policy": simulation.policy.value,

            "status": simulation.status.value,

            "success": (
                simulation.status == SimulationStatus.SUCCESS
            ),

            "distance": robot.distance,

            "total_cost": robot.distance * move_cost,

            "expanded_nodes": planner.total_expanded_nodes,

            "replanning_count": planner.replanning_count,

            "frontier_selections": simulation.frontier_selections,

            "planning_time_ms": (
                planner.total_execution_time * 1000
            ),

            "discovery_percentage": discovery,

            "unique_visited_cells": unique_cells,

            "revisited_cells": revisited_cells
        }