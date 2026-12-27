from src.environment.grid import Grid
from src.simulation import ExplorationPolicy, Simulation


def main():
    for policy in ExplorationPolicy:
        grid = Grid(5, 5, start=(0, 0), goal=(0, 4))
        grid.set_obstacle((0, 2))
        sim = Simulation(grid, policy=policy, max_steps=100)
        sim.start()
        print(f"\n{policy.value}")
        while not sim.is_finished():
            sim.step()
            print(f"Step {sim.robot.distance}: {sim.robot.position}, target={sim.current_target}")
        print(f"{sim.status.value} | moves={sim.robot.distance} | "
              f"replans={sim.planner.replanning_count} | frontiers={sim.frontier_selections}")


if __name__ == "__main__":
    main()
