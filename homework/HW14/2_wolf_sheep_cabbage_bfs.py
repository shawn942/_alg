"""
2. 狼、羊、甘藍菜過河問題 (BFS)

狀態 = (農夫, 狼, 羊, 菜) 各自在哪一岸，0 = 左岸, 1 = 右岸
初始 (0,0,0,0) -> 目標 (1,1,1,1)
限制：農夫不在時，狼不能和羊同岸、羊不能和菜同岸
船：只有農夫會划，一次最多再帶一樣東西
BFS 一層一層展開，第一次碰到目標就是「最少渡河次數」。
"""
from collections import deque

NAMES = ["農夫", "狼", "羊", "菜"]
START, GOAL = (0, 0, 0, 0), (1, 1, 1, 1)


def safe(s):
    f, w, g, c = s
    if w == g and f != g:   # 狼吃羊
        return False
    if g == c and f != g:   # 羊吃菜
        return False
    return True


def neighbors(s):
    f = s[0]
    for i in range(4):           # i=0 表示農夫自己過河
        if s[i] != f:            # 要帶的東西必須跟農夫同岸
            continue
        t = list(s)
        t[0] = 1 - f
        if i != 0:
            t[i] = 1 - f
        t = tuple(t)
        if safe(t):
            yield t, ("獨自" if i == 0 else "帶" + NAMES[i])


def bfs():
    parent = {START: None}
    q = deque([START])
    while q:
        s = q.popleft()
        if s == GOAL:
            break
        for t, move in neighbors(s):
            if t not in parent:      # 第一次看到才記錄 -> 保證最短
                parent[t] = (s, move)
                q.append(t)
    # 從目標回推路徑
    steps, s = [], GOAL
    while parent[s] is not None:
        prev, move = parent[s]
        steps.append((prev, move, s))
        s = prev
    return steps[::-1], len(parent)


def bank(s):
    left = [NAMES[i] for i in range(4) if s[i] == 0]
    right = [NAMES[i] for i in range(4) if s[i] == 1]
    return f"左岸{left} | 右岸{right}"


if __name__ == "__main__":
    steps, explored = bfs()
    print(f"最少需要 {len(steps)} 次渡河（共探索 {explored} 個狀態）")
    print("0:", bank(START))
    for k, (a, move, b) in enumerate(steps, 1):
        arrow = "→" if b[0] == 1 else "←"
        print(f"{k}: 農夫{move}{arrow}  {bank(b)}")
