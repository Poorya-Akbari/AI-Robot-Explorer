from src.environment.grid import Grid
from src.simulation import Simulation


grid = Grid(
    rows=5,
    cols=5,
    start=(0, 0),
    goal=(0, 4)
)

grid.set_obstacle((0, 2))

simulation = Simulation(grid)

simulation.start()

print("Simulation Started")
print("-" * 40)

while not simulation.is_finished():

    simulation.step()

    print("Step:", simulation.robot.distance)

    print("Position:", simulation.robot.position)

    print("Planned Path:", simulation.robot.planned_path)

    print("Replanning:", simulation.planner.replanning_count)

    print("Status:", simulation.status.value)

    print("-" * 40)


print("FINAL RESULT")

print("Status:", simulation.status.value)

print("Distance:", simulation.robot.distance)

print("Traveled Path:", simulation.robot.traveled_path)

print(
    "Replanning Count:",
    simulation.planner.replanning_count
)

print(
    "Expanded Nodes:",
    simulation.planner.total_expanded_nodes
)

print(
    "Execution Time:",
    simulation.planner.total_execution_time
)