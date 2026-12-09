"""
5b. IC 繞線 —— 多條線網 (multi-net) 的進階方法

真實晶片有成千上萬條線網，彼此不能共用格子，所以問題變成：
  (1) 循序繞線 (Sequential routing) + 拆線重繞 (Rip-up and Reroute)
      一條一條用 A* 繞，繞好的線變成障礙物。順序不好會卡死，
      卡死時把擋路的線拆掉、先繞被卡的那條，再把拆掉的重繞。
  (2) PathFinder 協商式繞線 (Negotiated Congestion, FPGA/ASIC 常用)
      先允許線網「共用」格子，但共用的格子成本會越來越高：
        cost(n) = (b + h(n)) * p(n)
        p = 目前擁擠度懲罰 (present congestion)，h = 歷史擁擠度 (history)
      每一輪全部重繞，大家互相「協商」，直到沒有格子被重複使用。
  (3) Steiner tree 多腳位線網
      一條線網有 3 個以上腳位時，要找連通所有腳位的最短樹（Steiner 樹，NP-hard）。
      這裡用常見的啟發式：先連兩個點，之後每次從「整棵已建好的樹」
      做多源 BFS 找最近的下一個腳位接上去（類似 Prim）。
"""
import heapq
from collections import deque

W, H = 10, 8
BLOCK = {(3, 3), (3, 4), (4, 3), (4, 4)}   # 晶片中間有一個巨集元件 (macro)
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def inside(p):
    return 0 <= p[0] < H and 0 <= p[1] < W


def md(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(s, t, cost):
    """cost(p) 回傳進入格子 p 的成本，None 表示不能走。"""
    g = {s: 0}
    parent = {s: None}
    heap = [(md(s, t), 0, s)]
    closed = set()
    while heap:
        _, gc, cur = heapq.heappop(heap)
        if cur in closed:
            continue
        closed.add(cur)
        if cur == t:
            path = [t]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            return path[::-1]
        for dr, dc in DIRS:
            nb = (cur[0] + dr, cur[1] + dc)
            if not inside(nb):
                continue
            c = cost(nb)
            if c is None:
                continue
            if gc + c < g.get(nb, float("inf")):
                g[nb] = gc + c
                parent[nb] = cur
                heapq.heappush(heap, (gc + c + md(nb, t), gc + c, nb))
    return None


# ---------------------------------------------------------------- (1)
def sequential_rip_up(nets, max_iter=20):
    pins = {p for s, t in nets.values() for p in (s, t)}
    order = list(nets)
    routes = {}
    for _ in range(max_iter):
        routes.clear()
        used = set()
        failed = None
        for name in order:
            s, t = nets[name]
            mine = {s, t}
            path = astar(s, t, lambda p: None if (p in BLOCK or p in used
                                                  or (p in pins and p not in mine)) else 1)
            if path is None:
                failed = name
                break
            routes[name] = path
            used |= set(path)
        if failed is None:
            return routes, order
        # 拆線重繞：把失敗的線網排到最前面再全部重來
        order.remove(failed)
        order.insert(0, failed)
    return None, order


# ---------------------------------------------------------------- (2)
def pathfinder(nets, iters=30, hfac=0.5, pfac_growth=1.6):
    pins = {p for s, t in nets.values() for p in (s, t)}
    hist = {}
    pfac = 0.5
    routes = {}
    for it in range(1, iters + 1):
        occ = {}
        for name, (s, t) in nets.items():
            mine = {s, t}

            def cost(p):
                if p in BLOCK or (p in pins and p not in mine):
                    return None
                share = occ.get(p, 0)                      # 已經有幾條線在用
                return (1 + hist.get(p, 0)) * (1 + pfac * share)
            path = astar(s, t, cost)
            routes[name] = path
            for p in path:
                occ[p] = occ.get(p, 0) + 1
        overused = [p for p, k in occ.items() if k > 1]
        if not overused:
            return routes, it
        for p in overused:                                # 累積歷史擁擠度
            hist[p] = hist.get(p, 0) + hfac * (occ[p] - 1)
        pfac *= pfac_growth
    return None, iters


# ---------------------------------------------------------------- (3)
def steiner_route(terminals, blocked=frozenset()):
    tree = {terminals[0]}
    remaining = set(terminals[1:])
    while remaining:
        # 多源 BFS：從整棵樹同時往外擴散，第一個碰到的腳位就接上
        parent = {p: None for p in tree}
        q = deque(tree)
        hit = None
        while q:
            cur = q.popleft()
            if cur in remaining:
                hit = cur
                break
            for dr, dc in DIRS:
                nb = (cur[0] + dr, cur[1] + dc)
                if inside(nb) and nb not in parent and nb not in BLOCK and nb not in blocked:
                    parent[nb] = cur
                    q.append(nb)
        if hit is None:
            return None
        p = hit
        while p is not None:
            tree.add(p)
            p = parent[p]
        remaining.discard(hit)
    return tree


# ---------------------------------------------------------------- 顯示
def draw(routes):
    g = [["." for _ in range(W)] for _ in range(H)]
    for p in BLOCK:
        g[p[0]][p[1]] = "#"
    for name, cells in routes.items():
        for r, c in cells:
            g[r][c] = name
    return "\n".join(" ".join(row) for row in g)


def wirelength(routes):
    return sum(len(p) - 1 for p in routes.values())


if __name__ == "__main__":
    # 三條會互相搶路的線網：照 a → b → c 的順序直接繞會失敗
    NETS = {
        "a": ((1, 7), (7, 6)),
        "b": ((0, 8), (3, 2)),
        "c": ((1, 5), (6, 7)),
    }

    print("=== (0) 直接照 a→b→c 循序繞線（不拆線） ===")
    r0, _ = sequential_rip_up(NETS, max_iter=1)
    print("成功" if r0 else "失敗：前面的線把後面的線擋死了")


    print("\n=== (1) 循序繞線 + 拆線重繞 ===")
    routes, order = sequential_rip_up(NETS)
    if routes:
        print("拆線重繞後成功，順序：", order, " 總線長：", wirelength(routes))
        print(draw(routes))
    else:
        print("循序繞線失敗")

    print("\n=== (2) PathFinder 協商式繞線 ===")
    routes, it = pathfinder(NETS)
    if routes:
        print(f"第 {it} 輪收斂（沒有共用格子），總線長：{wirelength(routes)}")
        print(draw(routes))
    else:
        print("沒有收斂")

    print("\n=== (3) 多腳位線網：Steiner 樹啟發式 ===")
    terms = [(0, 0), (0, 9), (7, 0), (7, 9), (5, 6)]
    tree = steiner_route(terms)
    print(f"{len(terms)} 個腳位，樹用了 {len(tree)} 格（{len(tree) - 1} 段線）")
    g = {"s": tree}
    out = draw(g).split("\n")
    out = [list(row.replace(" ", "")) for row in out]
    for r, c in terms:
        out[r][c] = "T"
    print("\n".join(" ".join(row) for row in out))
