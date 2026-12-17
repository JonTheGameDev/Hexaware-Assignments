"""
Python Track - Day 2 | Set 2 - Insurance Claims Processing
1 BST of claim IDs   2 Hashing for duplicate / near-duplicate claims   3 Approval-stage graph (BFS path, DFS loops)
4 Longest run of days > 100 claims (sliding window)   5 Merge two sorted lists (two pointers)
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
        if self.root is None: self.root = Node(k); return True
        cur = self.root
        while True:
            if k == cur.key: return False                    # duplicate claim ID ignored
            side = "left" if k < cur.key else "right"
            nxt = getattr(cur, side)
            if nxt is None: setattr(cur, side, Node(k)); return True
            cur = nxt
    def search(self, k):
        cur, steps = self.root, 0
        while cur:
            steps += 1
            if k == cur.key: return True, steps
            cur = cur.left if k < cur.key else cur.right
        return False, steps
    def inorder(self, n=0):
        n = self.root if n == 0 else n
        return self.inorder(n.left) + [n.key] + self.inorder(n.right) if n else []
    def preorder(self, n=0):
        n = self.root if n == 0 else n
        return [n.key] + self.preorder(n.left) + self.preorder(n.right) if n else []
    def postorder(self, n=0):
        n = self.root if n == 0 else n
        return self.postorder(n.left) + self.postorder(n.right) + [n.key] if n else []

def task1():
    banner("TASK 1 - BST of claim IDs")
    ids = [5042, 5017, 5088, 5003, 5029, 5061, 5101, 5010, 5035, 5075, 5017]   # 5017 repeated on purpose
    t = BST()
    for i in ids: print(f"  insert {i}: {'added' if t.insert(i) else 'duplicate ignored'}")
    print("Inorder  :", t.inorder()); print("Preorder :", t.preorder()); print("Postorder:", t.postorder())
    assert t.inorder() == sorted(set(ids))
    for q in (5035, 9999): print(f"search({q}) ->", t.search(q))
    e = BST(); print("Empty tree: inorder", e.inorder(), "| search(1) ->", e.search(1))
    print("INORDER traversal (left, node, right) returns claims in sorted order, because every left subtree holds "
          "smaller IDs and every right subtree larger IDs. Preorder copies/serialises the tree, postorder deletes it.\n"
          "Complexity: insert/search O(h) = O(log n) balanced, O(n) if IDs arrive already sorted; space O(n).")

# ---------------------------------------------------------------- TASK 2
class ChainedHashTable:
    """Hash table with separate chaining: each bucket is a list of (key, [claim ids])."""
    def __init__(self, size=7): self.size = size; self.buckets = [[] for _ in range(size)]
    def _h(self, key):
        h = 0
        for ch in key: h = (h * 31 + ord(ch)) % 1_000_003
        return h % self.size
    def add(self, key, claim_id):
        b = self.buckets[self._h(key)]
        for k, ids in b:
            if k == key: ids.append(claim_id); return
        b.append((key, [claim_id]))
    def groups(self): return [(k, ids) for b in self.buckets for k, ids in b]

def normalise(policy, date):
    return re.sub(r"\s+", "", policy).upper() + "|" + re.sub(r"\s+", "", date)

def find_duplicates(claims, table=None):
    table = table or ChainedHashTable(1009)
    for cid, policy, date in claims: table.add(normalise(policy, date), cid)
    return [(k, ids) for k, ids in table.groups() if len(ids) > 1], table

def task2():
    banner("TASK 2 - Duplicate / near-duplicate claims via hashing")
    claims = [(1, "POL-1001", "2026-09-12"), (2, "pol-1001", "2026-09-12"), (3, "POL - 1001", "2026-09-12"),
              (4, "POL-1002", "2026-09-12"), (5, "POL-1001", "2026-09-13"), (6, "Pol-2200", "2026-09-14"),
              (7, "POL-2200", "2026-09-14"), (8, "POL-3300", "2026-09-15")]
    for c in claims: print("  ", c)
    dups, table = find_duplicates(claims)
    print("\nDuplicate groups (normalised key -> claim IDs):")
    for k, ids in dups: print(f"  {k} -> {ids}")
    assert sorted(ids for _, ids in dups) == [[1, 2, 3], [6, 7]]
    print("Not flagged: claim 4 (different policy), claim 5 (different incident date), claim 8 (unique).")
    print("\nTests: empty input ->", find_duplicates([])[0], "| no duplicates ->", find_duplicates([(1, "A1", "d"), (2, "B2", "d")])[0],
          "| all identical ->", find_duplicates([(1, "A1", "d"), (2, "a1", "d"), (3, " A 1 ", "d")])[0])
    small = ChainedHashTable(3)                                # tiny table to FORCE collisions
    keys = [normalise(p, d) for _, p, d in claims]
    for i, k in enumerate(keys): small.add(k, i + 1)
    print("\nCollision demo with only 3 buckets:")
    for i, b in enumerate(small.buckets): print(f"  bucket {i}: {[k for k, _ in b]}")
    print("Collision handling: separate chaining - claims whose keys hash to the same bucket are kept in that bucket's "
          "list, and the full normalised key is compared on look-up, so two DIFFERENT claims sharing a bucket are never "
          "mistaken for duplicates. (Python's dict uses open addressing instead; same effect.)\n"
          "Normalisation (strip whitespace, upper-case) turns near-duplicates into identical keys.\n"
          "Complexity: O(n * L) time for n claims with key length L, O(n) space; nested comparison would be O(n^2).")

# ---------------------------------------------------------------- TASK 3
STAGES = {"Registration": ["Assessment"],
          "Assessment": ["Surveyor", "Settlement"],            # small claims skip the surveyor
          "Surveyor": ["Assessment", "Settlement"],            # Surveyor -> Assessment = re-assessment loop
          "Settlement": []}

def bfs_shortest_path(g, s, t):
    if s not in g or t not in g: return None
    prev, q = {s: None}, deque([s])
    while q:
        u = q.popleft()
        if u == t:
            path = []
            while u is not None: path.append(u); u = prev[u]
            return path[::-1]
        for v in g[u]:
            if v not in prev: prev[v] = u; q.append(v)
    return None

def dfs_find_cycle(g):
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in g}; stack_path = []
    def visit(u):
        color[u] = GREY; stack_path.append(u)
        for v in g[u]:
            if color[v] == GREY: return stack_path[stack_path.index(v):] + [v]
            if color[v] == WHITE:
                c = visit(v)
                if c: return c
        color[u] = BLACK; stack_path.pop(); return None
    for n in g:
        if color[n] == WHITE:
            c = visit(n)
            if c: return c
    return None

def task3():
    banner("TASK 3 - Claim approval stages as a directed graph")
    print("Adjacency list:"); [print(f"  {k:<13}-> {v}") for k, v in STAGES.items()]
    for s, t in (("Registration", "Settlement"), ("Registration", "Surveyor"), ("Surveyor", "Settlement"), ("Settlement", "Registration"), ("Registration", "Registration")):
        p = bfs_shortest_path(STAGES, s, t)
        print(f"BFS shortest path {s} -> {t}: {' -> '.join(p) + f'  ({len(p)-1} step(s))' if p else 'no path'}")
    c = dfs_find_cycle(STAGES)
    print("\nDFS loop detection:", " -> ".join(c) if c else "no loop", "  (re-assessment loop)")
    acyclic = {k: [v for v in vs if not (k == "Surveyor" and v == "Assessment")] for k, vs in STAGES.items()}
    print("After removing Surveyor -> Assessment:", dfs_find_cycle(acyclic) or "no loop")
    print("Empty graph:", bfs_shortest_path({}, "A", "B"), dfs_find_cycle({}))
    print("BFS explores stage by stage, so the first time it reaches the target is the fewest-steps route. "
          "DFS marks nodes GREY while on the current path; reaching a GREY node again is a back edge = a loop.\n"
          "Complexity: both O(V + E) time, O(V) space.")

# ---------------------------------------------------------------- TASK 4
def longest_run_above(daily, threshold=100):
    best_len = best_start = 0; left = 0
    for right, v in enumerate(daily):
        if v <= threshold: left = right + 1                   # window broken -> restart after this day
        elif right - left + 1 > best_len: best_len, best_start = right - left + 1, left
    return best_start, best_len

def task4():
    banner("TASK 4 - Longest run of consecutive days with more than 100 claims (sliding window)")
    daily = [80, 95, 120, 130, 99, 105, 140, 160, 175, 110, 90, 70, 101, 102, 60, 150, 100, 101]
    s, n = longest_run_above(daily)
    print("Daily claims:", daily)
    print(f"Longest run: {n} days, day {s+1} to day {s+n}: {daily[s:s+n]}")
    for name, d in (("empty", []), ("none above 100", [50, 100, 99]), ("all above", [101, 120, 130]), ("tie -> first run", [150, 90, 150])):
        print(f"  test {name:<16}: {longest_run_above(d)}")
    print("The window [left, right] grows while days exceed 100 and resets to just after any day <= 100. "
          "O(n) time, O(1) space (one pass, no nested loops).")

# ---------------------------------------------------------------- TASK 5
def merge_sorted(a, b):
    i = j = 0; out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]: out.append(a[i]); i += 1             # <= keeps office A first on ties
        else: out.append(b[j]); j += 1
    out.extend(a[i:]); out.extend(b[j:])
    return out

def task5():
    banner("TASK 5 - Merge two sorted claim lists (two pointers, no re-sorting)")
    north = [1003, 1010, 1010, 1025, 1040]; south = [1001, 1010, 1031, 1050, 1060, 1070]
    print("North:", north); print("South:", south); print("Merged:", merge_sorted(north, south))
    for name, a, b in (("both empty", [], []), ("north empty", [], [3, 4]), ("south empty", [1, 2], []), ("all duplicates", [5, 5], [5, 5])):
        print(f"  test {name:<15}: {merge_sorted(a, b)}")
    assert merge_sorted(north, south) == sorted(north + south)
    print("One pointer per list; always take the smaller head. O(n + m) time, O(n + m) output space; sorting the "
          "concatenation would cost O((n+m) log(n+m)).")

def complexity_table():
    banner("COMPLEXITY TABLE")
    rows = [("BST insert/search", "O(log n) balanced / O(n) skewed", "O(n)"),
            ("BST traversals", "O(n)", "O(h)"),
            ("Hash duplicate detection", "O(n*L) average", "O(n)"),
            ("BFS shortest path", "O(V+E)", "O(V)"),
            ("DFS loop detection", "O(V+E)", "O(V)"),
            ("Sliding window longest run", "O(n)", "O(1)"),
            ("Two-pointer merge", "O(n+m)", "O(n+m)")]
    print(f"{'Solution':<30}{'Time':<34}Space")
    for r in rows: print(f"{r[0]:<30}{r[1]:<34}{r[2]}")

if __name__ == "__main__":
    task1(); task2(); task3(); task4(); task5(); complexity_table()
