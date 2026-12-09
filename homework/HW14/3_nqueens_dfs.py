"""
3. 八皇后問題 (DFS + 剪枝 / 回溯)

一列放一個皇后，queens[r] = 第 r 列皇后所在的欄。
用三個集合記錄被佔用的「欄」、「主對角線 r-c」、「副對角線 r+c」，
衝突就直接剪掉，不往下搜尋。
"""
import sys


def solve(n):
    solutions = []
    queens = []
    cols, d1, d2 = set(), set(), set()
    nodes = 0

    def dfs(r):
        nonlocal nodes
        nodes += 1
        if r == n:
            solutions.append(queens[:])
            return
        for c in range(n):
            if c in cols or (r - c) in d1 or (r + c) in d2:
                continue                       # 剪枝
            queens.append(c); cols.add(c); d1.add(r - c); d2.add(r + c)
            dfs(r + 1)
            queens.pop(); cols.remove(c); d1.remove(r - c); d2.remove(r + c)  # 回溯

    dfs(0)
    return solutions, nodes


def board(sol):
    n = len(sol)
    return "\n".join(" ".join("Q" if sol[r] == c else "." for c in range(n)) for r in range(n))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    sols, nodes = solve(n)
    print(f"{n} 皇后共有 {len(sols)} 組解（搜尋了 {nodes} 個節點）")
    if sols:
        print("第一組解：", sols[0])
        print(board(sols[0]))
