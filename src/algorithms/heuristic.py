def manhattan_distance(
    position: tuple[int, int],
    goal: tuple[int, int]
) -> int:

    row1, col1 = position

    row2, col2 = goal

    row_distance = abs(row1 - row2)

    col_distance = abs(col1 - col2)

    return row_distance + col_distance