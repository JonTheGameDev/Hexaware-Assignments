"""
Python Track - Day 2 | Set 3 - Logistics Network and Delivery Windows
1 BST of hub codes (height, sorted-input effect)   2 Parcel hash map + double-scan check
3 Hub graph: BFS fewest hops, DFS reachability      4 Best 4-hour window by average (sliding window)
5 Two pointers: palindromic route of hub codes
"""
import re
from collections import deque

def banner(t): print("\n" + "=" * 74 + f"\n{t}\n" + "=" * 74)

# ---------------------------------------------------------------- TASK 1
class Node:
    def __init__(self, k): self.key, self.left, self.right = k, None, None

class BST:
    def __init__(self): self.root = None
    def insert(self, k):
        if self.root is None: self.root = Node(k); return
        cur = self.root
        while True:
            if k == cur.key: return
            side = "left" if k < cur.key else "right"
            nxt = getattr(cur, side)
            if nxt is None: setattr(cur, side, Node(k)); return
            cur = nxt
    def search(self, k):
        cur, steps = self.root, 0
        while cur:
            steps += 1
            if k == cur.key: return True, steps
            cur = cur.left if k < cur.key else cur.right
        return False, steps
    def height(self, n=0):
        n = self.root if n == 0 else n
        return 1 + max(self.height(n.left), self.height(n.right)) if n else 0      # empty tree = 0
    def inorder(self, n=0):
        n = self.root if n == 0 else n
        return self.inorder(n.left) + [n.key] + self.inorder(n.right) if n else []

def build(order):
    t = BST()
    for k in order: t.insert(k)
    return t

def task1():
    banner("TASK 1 - BST of hub codes: height and the effect of sorted input")
    given = ["NAG", "HYD", "DEL", "MAA", "BOM", "CCU", "BLR", "AMD", "JAI", "PNQ"]
    t = build(given)
    print("Insertion order:", given); print("Inorder (sorted):", t.inorder()); print("Height:", t.height())
    for q in ("BLR", "LKO"): print(f"search({q}) ->", t.search(q))
    srt = sorted(given); ts = build(srt)
    print("\nSorted insertion order:", srt)
    print(f"Height with sorted input: {ts.height()} (= n, the tree is a straight chain); search('PNQ') -> {ts.search('PNQ')}")
    def middle_first(a):
        return [] if not a else [a[len(a) // 2]] + middle_first(a[:len(a) // 2]) + middle_first(a[len(a) // 2 + 1:])
    mid = middle_first(srt)
    print(f"Same hubs, middle-first order {mid}: height {build(mid).height()} (balanced, ceil(log2(11)) = 4)")
    print("Empty tree height:", BST().height())
    print("Explanation: a BST puts every new key under the first free branch. If keys arrive in sorted order each one "
          "goes to the right of the previous, so the tree degenerates into a linked list: height n and O(n) search "
          "instead of O(log n). Randomised or middle-first order (or a self-balancing tree such as AVL / red-black) "
          "keeps the height near log2(n).")

# ---------------------------------------------------------------- TASK 2
def parcel_lookup(scans):
    """tracking number -> list of (hub, time) scans, in the order recorded."""
    d = {}
    for trk, hub, ts in scans: d.setdefault(trk, []).append((hub, ts))
    return d

def double_scans(scans):
    """Parcels scanned more than once at the SAME hub -> {(tracking, hub): [times]}."""
    seen = {}
    for trk, hub, ts in scans: seen.setdefault((trk, hub), []).append(ts)
    return {k: v for k, v in seen.items() if len(v) > 1}

def task2():
    banner("TASK 2 - Parcel tracking look-up and double-scan check")
    scans = [("TRK1001", "NAG", "08:05"), ("TRK1001", "HYD", "14:20"), ("TRK1002", "DEL", "09:00"),
             ("TRK1002", "DEL", "09:03"), ("TRK1003", "BOM", "10:15"), ("TRK1001", "HYD", "14:22"),
             ("TRK1004", "MAA", "11:00"), ("TRK1002", "DEL", "09:40"), ("TRK1003", "BLR", "18:30")]
    look = parcel_lookup(scans)
    print("Look-up TRK1001:", look["TRK1001"]); print("Look-up TRK9999:", look.get("TRK9999", "not found"))
    dbl = double_scans(scans)
    print("\nParcels scanned twice (or more) at the same hub:")
    for (trk, hub), times in dbl.items(): print(f"  {trk} at {hub}: {len(times)} scans at {times}")
    assert set(dbl) == {("TRK1001", "HYD"), ("TRK1002", "DEL")}
    print("Not flagged: TRK1003 (scanned at two DIFFERENT hubs - normal journey), TRK1004 (single scan).")
    print("Empty input ->", double_scans([]), "| lookup ->", parcel_lookup([]))
    print("Design: a hash map keyed by tracking number gives O(1) average look-up; a second map keyed by "
          "(tracking number, hub) counts scans, so any count above 1 is a double scan. One pass: O(n) time, "
          "O(n) space, versus O(n^2) for comparing every pair of scans.")

# ---------------------------------------------------------------- TASK 3
HUBS = {"NAG": ["DEL", "BOM", "HYD", "CCU"],           # NAG = central depot (Nagpur)
        "DEL": ["NAG", "AMD", "CCU"],
        "BOM": ["NAG", "AMD", "BLR"],
        "AMD": ["DEL", "BOM"],
        "HYD": ["NAG", "BLR", "MAA"],
        "BLR": ["BOM", "HYD", "MAA"],
        "MAA": ["HYD", "BLR", "CCU"],
        "CCU": ["NAG", "DEL", "MAA"],
        "GAU": ["IXA"],                                 # north-east feeder pair, not yet linked to the main network
        "IXA": ["GAU"]}

def bfs_route(g, s, t):
    if s not in g or t not in g: return None
    prev, q = {s: None}, deque([s])
    while q:
        u = q.popleft()
        if u == t:
            p = []
            while u is not None: p.append(u); u = prev[u]
            return p[::-1]
        for v in g[u]:
            if v not in prev: prev[v] = u; q.append(v)
    return None

def dfs_reachable(g, start):
    order, seen, stack = [], {start}, [start]
    while stack:
        u = stack.pop(); order.append(u)
        for v in reversed(g[u]):
            if v not in seen: seen.add(v); stack.append(v)
    return order

def task3():
    banner("TASK 3 - Hub network: fewest hops (BFS) and reachability from the depot (DFS)")
    assert all(u in HUBS[v] for u in HUBS for v in HUBS[u]), "routes must be two-way"
    print("Adjacency list (10 hubs, two-way routes; NAG = central depot):")
    for k, v in HUBS.items(): print(f"  {k} : {v}")
    for s, t in (("DEL", "MAA"), ("AMD", "MAA"), ("BOM", "CCU"), ("NAG", "NAG"), ("DEL", "GAU")):
        p = bfs_route(HUBS, s, t)
        print(f"Fewest hops {s} -> {t}: {' -> '.join(p) + f'  ({len(p)-1} hop(s))' if p else 'no route'}")
    r = dfs_reachable(HUBS, "NAG")
    print(f"\nDFS from central depot NAG reaches {len(r)} hubs, visit order: {r}")
    print("Not reachable from NAG:", sorted(set(HUBS) - set(r)), "-> candidates for a new link")
    print("Unknown hub ->", bfs_route(HUBS, "XXX", "DEL"))
    print("BFS visits hubs in order of hop distance, so the first time it meets the target is the minimum-hop route. "
          "DFS goes as deep as possible before backtracking and is ideal for 'everything reachable' questions. "
          "An adjacency list stores only real routes (O(V+E)) where a matrix would need V^2 cells. Both traversals: O(V+E) time, O(V) space.")

# ---------------------------------------------------------------- TASK 4
def best_window_avg(counts, k=4):
    if k <= 0 or len(counts) < k: return None
    cur = best = sum(counts[:k]); start = 0
    for i in range(k, len(counts)):
        cur += counts[i] - counts[i - k]
        if cur > best: best, start = cur, i - k + 1
    return start, best / k

def task4():
    banner("TASK 4 - 4-hour window with the highest average parcel count (sliding window)")
    counts = [120, 90, 70, 60, 55, 80, 150, 260, 340, 410, 380, 300, 280, 310, 390, 420, 450, 360, 280, 220, 180, 150, 140, 130]
    print("Hourly parcel counts (00:00-23:00):\n ", counts)
    s, avg = best_window_avg(counts)
    print(f"Best 4-hour window: {s:02d}:00-{s+4:02d}:00, average {avg:.2f} parcels/hour, window {counts[s:s+4]}")
    brute = max(range(len(counts) - 3), key=lambda i: sum(counts[i:i + 4]))
    print("Brute-force check agrees:", brute == s)
    print("Edge cases: fewer than 4 hours ->", best_window_avg([10, 20, 30]), "| empty ->", best_window_avg([]),
          "| all equal ->", best_window_avg([5] * 6))
    print("Slide the window by adding the new hour and dropping the oldest, so each step is O(1). "
          "The highest sum also has the highest average (same window size). Total O(n) time, O(1) space; brute force O(n*k).")

# ---------------------------------------------------------------- TASK 5
def route_tokens(text):
    toks = re.findall(r"[A-Za-z0-9]+", text)
    if len(toks) == 1 and len(toks[0]) % 3 == 0 and len(toks[0]) > 3:          # no separators: split into 3-letter hub codes
        toks = [toks[0][i:i + 3] for i in range(0, len(toks[0]), 3)]
    return [t.upper() for t in toks]

def is_route_palindrome(text):
    t = route_tokens(text); i, j = 0, len(t) - 1
    while i < j:
        if t[i] != t[j]: return False
        i += 1; j -= 1
    return True

def task5():
    banner("TASK 5 - Is the delivery route a palindrome of hub codes? (two pointers)")
    tests = ["DEL-BOM-BLR-BOM-DEL", "del > bom > blr > bom > del", "NAG, HYD, MAA, HYD, NAG", "DELBOMBLRBOMDEL",
             "DEL-BOM-BLR-HYD-DEL", "DEL-MAA-LED", "NAG", "", "BOM-BOM", "  Del / Bom /bOm / DEL  "]
    for s in tests: print(f"  {s!r:<34} -> {route_tokens(s)} -> {is_route_palindrome(s)}")
    assert is_route_palindrome("DEL-BOM-BLR-BOM-DEL") and not is_route_palindrome("DEL-MAA-LED")
    print("Hub codes are compared as whole tokens: 'DEL-MAA-LED' reads the same letter by letter but the route "
          "DEL -> MAA -> LED is not a mirror of hubs, so it is correctly rejected. An empty route is treated as a "
          "palindrome (nothing to mismatch). Two pointers start at both ends and move inward comparing hub codes: "
          "O(n) time, O(1) extra space apart from the cleaned token list.")

if __name__ == "__main__":
    task1(); task2(); task3(); task4(); task5()
