"""
4. NPC 搜尋玩家問題 (A*)

N = NPC, P = 玩家, # = 障礙物
f(n) = g(n) + h(n)
  g = 從 NPC 走到 n 的實際步數
  h = n 到玩家的曼哈頓距離（四方向移動時可採納 admissible，保證最短）
同一張地圖也跑一次 BFS，比較兩者展開的節點數。
"""
import heapq
from collections import deque

MAP = [
    "....................",
    ".N........#.........",
    "..........#.........",
    "..######..#..#####..",
    "..........#......#..",
    "..........#......#..",
    "...#####..#..#...#..",
    "...#..............P.",
    "...#................",
    "....................",
]

DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def find(ch):
    for r, row in enumerate(MAP):
        if ch in row:
            return (r, row.index(ch))


def passable(p):
    r, c = p
    return 0 <= r < len(MAP) and 0 <= c < len(MAP[0]) and MAP[r][c] != "#"


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def rebuild(parent, goal):
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


def astar(start, goal):
    open_heap = [(manhattan(start, goal), 0, start)]
    g = {start: 0}
    parent = {start: None}
    closed = set()
    while open_heap:
        f, gc, cur = heapq.heappop(open_heap)
        if cur in closed:
            continue
        closed.add(cur)
        if cur == goal:
            return rebuild(parent, goal), len(closed)
        for dr, dc in DIRS:
            nb = (cur[0] + dr, cur[1] + dc)
            if not passable(nb):
                continue
            ng = gc + 1
            if ng < g.get(nb, float("inf")):
                g[nb] = ng
                parent[nb] = cur
                heapq.heappush(open_heap, (ng + manhattan(nb, goal), ng, nb))
    return None, len(closed)


def bfs(start, goal):
    parent = {start: None}
    q = deque([start])
    expanded = 0
    while q:
        cur = q.popleft()
        expanded += 1
        if cur == goal:
            return rebuild(parent, goal), expanded
        for dr, dc in DIRS:
            nb = (cur[0] + dr, cur[1] + dc)
            if passable(nb) and nb not in parent:
                parent[nb] = cur
                q.append(nb)
    return None, expanded


def show(path):
    g = [list(row) for row in MAP]
    for r, c in path[1:-1]:
        g[r][c] = "*"
    return "\n".join("".join(row) for row in g)


if __name__ == "__main__":
    npc, player = find("N"), find("P")
    p1, e1 = astar(npc, player)
    p2, e2 = bfs(npc, player)
    print(f"A*  : 路徑長 {len(p1) - 1}，展開 {e1} 個節點")
    print(f"BFS : 路徑長 {len(p2) - 1}，展開 {e2} 個節點")
    print(show(p1))
