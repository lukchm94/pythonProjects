# # Given an m x n 2D binary grid grid which represents
# a map of '1's (land) and '0's (water),
# return the number of islands.

# An island is surrounded by water and is formed by connecting adjacent
# lands horizontally or vertically.
#  You may assume all four edges of the grid are all surrounded by water.

grid1 = [
    ["1", "1", "1", "1", "0"],
    ["1", "1", "0", "1", "0"],
    ["1", "1", "0", "0", "0"],
    ["0", "0", "0", "0", "0"],
]

grid2 = [
    ["1", "1", "0", "0", "0"],
    ["1", "1", "0", "0", "0"],
    ["0", "0", "1", "0", "0"],
    ["0", "0", "0", "1", "1"],
]

grid3 = [
    ["0", "0", "0", "0"],
    ["0", "1", "0", "0"],
    ["0", "0", "1", "0"],
    ["0", "0", "0", "0"],
    ["0", "1", "0", "1"],
]


def num_islands(grid: list[list[str]]) -> int:

    rows = len(grid)
    columns = len(grid[0])

    islands: int = 0
    visited: set[tuple[int, int]] = set()

    for ix in range(rows):
        for iy in range(columns):
            if grid[ix][iy] == "0":
                continue

            if (ix, iy) not in visited:
                islands += 1
                visited.add((ix, iy))

                is_island_check = [(ix, iy)]

                while is_island_check:
                    checking_x, checking_y = is_island_check.pop()
                    candidates = [
                        (checking_x - 1, checking_y),
                        (checking_x + 1, checking_y),
                        (checking_x, checking_y - 1),
                        (checking_x, checking_y + 1),
                    ]

                    for x, y in candidates:
                        if x < 0 or x >= rows or y < 0 or y >= columns:
                            continue
                        coordinates = (x, y)

                        if grid[x][y] == "1" and coordinates not in visited:
                            is_island_check.append(coordinates)
                            visited.add(coordinates)

    return islands


if __name__ == "__main__":
    for g in [grid1, grid2, grid3]:
        islands = num_islands(g)
        print(islands)
