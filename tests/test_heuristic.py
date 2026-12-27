import pytest

from src.algorithms.heuristic import manhattan_distance


@pytest.mark.parametrize(
    "position, goal, expected",
    [
        ((0, 0), (0, 0), 0),
        ((0, 0), (4, 4), 8),
        ((2, 3), (2, 7), 4),
        ((3, 5), (8, 5), 5),
        ((4, 4), (0, 0), 8),
        ((1, 2), (4, 4), 5),
        ((0, 0), (19, 19), 38),
    ]
)
def test_manhattan_distance(position, goal, expected):

    result = manhattan_distance(position, goal)

    assert result == expected