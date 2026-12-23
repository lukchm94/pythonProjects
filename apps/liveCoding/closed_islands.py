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
