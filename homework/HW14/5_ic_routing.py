"""
5a. IC 設計中的電路繞線問題 —— 單條線網 (two-pin net) 的三種經典迷宮繞線法

晶片被切成格子 (grid)，# 是已被佔用的格子（元件或別條線）。
要把腳位 A 連到腳位B，走的格子不能碰到 #，線越短越好。

  (1) Lee 演算法     : 從 A 開始做 BFS「波前擴散」，一定找到最短路，但展開格子最多。
  (2) Hadlock 演算法 : 用「繞道數 detour」當優先權——朝目標走不算繞道、遠離目標 +1。
                       用 0-1 BFS (deque) 實作，最短路長 = 曼哈頓距離 + 2*detour。
  (3) A* 繞線        : f = g + 曼哈頓距離，往目標方向優先展開。
三者路徑長都一樣（都是最短），差別在「展開了多少格」= 執行時間。
"""
import heapq
from collections import deque

GRID = [
    "............",
    "..A....#....",
    ".......#....",
    "..######....",
    ".......#..B.",
    ".......#....",
    "............",
]
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def find(grid, ch):
    for r, row in enumerate(grid):
        if ch in row:
            return (r, row.index(ch))


def ok(grid, p):
    r, c = p
    return 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#"


def md(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def backtrace(parent, t):
    path = [t]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def lee(grid, s, t):
    parent = {s: None}
    q = deque([s])
    expanded = 0
    while q:
        cur = q.popleft()
        expanded += 1
        if cur == t:
            return backtrace(parent, t), expanded
        for dr, dc in DIRS:
            nb = (cur[0] + dr, cur[1] + dc)
            if ok(grid, nb) and nb not in parent:
                parent[nb] = cur
                q.append(nb)
    return None, expanded


def hadlock(grid, s, t):
    detour = {s: 0}
    parent = {s: None}
    done = set()
    dq = deque([s])
    expanded = 0
    while dq:
        cur = dq.popleft()
        if cur in done:
            continue
        done.add(cur)
        expanded += 1
        if cur == t:
            return backtrace(parent, t), expanded
        for dr, dc in DIRS:
            nb = (cur[0] + dr, cur[1] + dc)
            if not ok(grid, nb) or nb in done:
                continue
            w = 0 if md(nb, t) < md(cur, t) else 1   # 遠離目標 = 繞道 +1
            nd = detour[cur] + w
            if nd < detour.get(nb, 10**9):
                detour[nb] = nd
                parent[nb] = cur
                (dq.appendleft if w == 0 else dq.append)(nb)
    return None, expanded


def astar(grid, s, t):
    g = {s: 0}
    parent = {s: None}
    closed = set()
    heap = [(md(s, t), 0, s)]
    while heap:
        _, gc, cur = heapq.heappop(heap)
        if cur in closed:
            continue
        closed.add(cur)
        if cur == t:
            return backtrace(parent, t), len(closed)
        for dr, dc in DIRS:
            nb = (cur[0] + dr, cur[1] + dc)
            if ok(grid, nb) and gc + 1 < g.get(nb, 10**9):
                g[nb] = gc + 1
                parent[nb] = cur
                heapq.heappush(heap, (gc + 1 + md(nb, t), gc + 1, nb))
    return None, len(closed)


def draw(grid, path):
    g = [list(row) for row in grid]
    for r, c in path[1:-1]:
        g[r][c] = "*"
    return "\n".join("".join(row) for row in g)


if __name__ == "__main__":
    s, t = find(GRID, "A"), find(GRID, "B")
    print(f"A={s}  B={t}  曼哈頓距離={md(s, t)}\n")
    for name, fn in [("Lee (BFS)", lee), ("Hadlock", hadlock), ("A*", astar)]:
        path, exp = fn(GRID, s, t)
        print(f"{name:10s}: 線長 {len(path) - 1:2d}，展開 {exp:3d} 格")
    print()
    print(draw(GRID, astar(GRID, s, t)[0]))
