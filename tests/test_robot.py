from src.robot.robot import Robot
from src.robot.sensor import Sensor


def test_sensor():

    real_map = [
        [0, 0, 0, 1, 0],
        [0, 1, 0, 1, 0],
        [0, 1, 0, 0, 0],
        [0, 0, 1, 1, 0],
        [0, 0, 0, 0, 0]
    ]

    robot = Robot((2, 2), (4, 4), 5, 5)

    sensor = Sensor()

    print("Before Scan:")

    for row in robot.known_map:
        print(row)

    discovered = sensor.scan(robot, real_map)

    print("After Scan:")

    for row in robot.known_map:
        print(row)

    print("Discovered Cells:", discovered)

    assert len(discovered) == 4
    assert robot.known_map[1][2] == 0
    assert robot.known_map[3][2] == 1
    assert robot.known_map[2][1] == 1
    assert robot.known_map[2][3] == 0
    assert robot.known_map[0][0] == -1

def test_move():

    real_map = [
        [0, 0, 0, 1, 0],
        [0, 1, 0, 1, 0],
        [0, 1, 0, 0, 0],
        [0, 0, 1, 1, 0],
        [0, 0, 0, 0, 0]
    ]

    robot = Robot((2, 2), (4, 4), 5, 5)

    sensor = Sensor()

    # Unknown cell
    assert robot.move((2, 3)) is False

    sensor.scan(robot, real_map)

    # Move into obstacle
    assert robot.move((2, 1)) is False

    # Diagonal movement
    assert robot.move((1, 3)) is False

    # Outside the map
    assert robot.move((-1, 2)) is False

    # Jump over cells
    assert robot.move((2, 4)) is False

    # Stay in the same position
    assert robot.move((2, 2)) is False

    # Check unchanged state
    assert robot.position == (2, 2)
    assert robot.distance == 0
    assert robot.traveled_path == [(2, 2)]

    # Valid movement
    assert robot.move((2, 3)) is True

    assert robot.position == (2, 3)
    assert robot.distance == 1

    assert robot.traveled_path == [
        (2, 2),
        (2, 3)
    ]

    print("Position:", robot.position)
    print("Distance:", robot.distance)
    print("Traveled Path:", robot.traveled_path)
def test_reset():

    real_map = [
        [0, 0, 0, 1, 0],
        [0, 1, 0, 1, 0],
        [0, 1, 0, 0, 0],
        [0, 0, 1, 1, 0],
        [0, 0, 0, 0, 0]
    ]

    robot = Robot((2, 2), (4, 4), 5, 5)

    sensor = Sensor()

    sensor.scan(robot, real_map)

    assert robot.move((2, 3)) is True

    robot.planned_path = [(2, 4), (3, 4)]

    print("Before Reset:")
    print("Position:", robot.position)
    print("Distance:", robot.distance)
    print("Path:", robot.traveled_path)

    robot.reset()

    print("After Reset:")
    print("Position:", robot.position)
    print("Distance:", robot.distance)
    print("Path:", robot.traveled_path)

    assert robot.position == (2, 2)
    assert robot.distance == 0
    assert robot.goal == (4, 4)

    assert robot.traveled_path == [(2, 2)]
    assert robot.planned_path == []

    assert robot.known_map[2][2] == 0
    assert robot.known_map[2][3] == -1
    assert robot.known_map[2][1] == -1

    assert robot.reached_goal() is False