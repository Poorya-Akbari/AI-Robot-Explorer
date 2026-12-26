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