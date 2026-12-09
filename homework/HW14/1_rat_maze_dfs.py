"""
1. 老鼠走迷宮問題 (DFS + 回溯)

地圖符號：
  S = 起點, E = 終點, # = 牆, . = 通道
輸出：一條從 S 到 E 的路徑（用 * 標示）
"""

MAZE = [
    "##########",
    "#S..#....#",
    "#.#.#.##.#",
    "#.#...#..#",
    "#.####.#.#",
    "#....#.#.#",
    "####.#.#.#",
    "#....#...#",
    "#.##.###E#",
    "##########",
]

DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # 右、下、左、上


def find(grid, ch):
    for r, row in enumerate(grid):
        c = row.find(ch)
        if c != -1:
            return (r, c)
    return None


def dfs(grid, pos, goal, visited, path):
    """遞迴 DFS：走進去 -> 試四個方向 -> 走不通就回溯（pop）。"""
    r, c = pos
    if grid[r][c] == "#" or pos in visited:
        return False
    visited.add(pos)          # 標記走過，避免繞圈
    path.append(pos)          # 推入路徑堆疊
    if pos == goal:
        return True
    for dr, dc in DIRS:
        if dfs(grid, (r + dr, c + dc), goal, visited, path):
            return True
    path.pop()                # 此路不通，回溯
    return False


def show(grid, path):
    g = [list(row) for row in grid]
    for r, c in path:
        if g[r][c] == ".":
            g[r][c] = "*"
    return "\n".join("".join(row) for row in g)


if __name__ == "__main__":
    start, goal = find(MAZE, "S"), find(MAZE, "E")
    path = []
    if dfs(MAZE, start, goal, set(), path):
        print(f"找到路徑，共 {len(path) - 1} 步：")
        print(show(MAZE, path))
        print("路徑座標：", path)
    else:
        print("沒有路可以走到終點")
