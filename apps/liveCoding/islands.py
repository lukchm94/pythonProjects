"""Return the size (number of "1" cells) of the largest connected island.

Hint: track area inside your component traversal; do not mutate the grid.
"""


def max_area_of_island(grid: list[list[str]]) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    g = [
        ["0", "0", "1", "0", "0"],
        ["0", "1", "1", "1", "0"],
        ["0", "0", "0", "0", "1"],
    ]
    assert max_area_of_island(g) == 4
    assert max_area_of_island([["0", "0"], ["0", "0"]]) == 0


"""Count connected "0" regions completely surrounded by "1"s (not touching edges).

Hint: still traverse edge-touching "0" regions so they are marked visited.
"""


def closed_island_count(grid: list[list[str]]) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    g = [
        ["1", "1", "1", "1", "0"],
        ["1", "0", "1", "0", "1"],
        ["1", "1", "1", "1", "1"],
    ]
    assert closed_island_count(g) == 1


"""Count islands in grid2 whose cells are all "1" in grid1.

Hint: check grid1 while draining the full grid2 component.
"""


def count_sub_islands(grid1: list[list[str]], grid2: list[list[str]]) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    g1 = [["1", "1", "0"], ["1", "0", "0"], ["0", "0", "1"]]
    g2 = [["1", "1", "0"], ["0", "0", "0"], ["0", "0", "1"]]
    assert count_sub_islands(g1, g2) == 2
