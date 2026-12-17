"""
Python Track - Day 2 | Set 1 - E-Commerce Catalogue and Traffic Analysis
1 BST  2 Hash table (chaining) vs dict  3 Graph: deployment order + cycle detection
4 Sliding window  5 Two pointers
"""
import random, time
from collections import deque

random.seed(7)

def banner(t):
    print("\n" + "=" * 72 + f"\n{t}\n" + "=" * 72)

# --------------------------------------------------------------------------
# TASK 1 - Binary Search Tree of product categories
# --------------------------------------------------------------------------
class BSTNode:
    def __init__(self, key): self.key, self.left, self.right = key, None, None

class BST:
    def __init__(self): self.root = None
    def insert(self, key):
        if self.root is None:
            self.root = BSTNode(key); return
        cur = self.root
        while True:
            if key == cur.key: return                     # ignore duplicates
            side = "left" if key < cur.key else "right"
            nxt = getattr(cur, side)
            if nxt is None:
                setattr(cur, side, BSTNode(key)); return
            cur = nxt
    def search(self, key):
        cur, steps = self.root, 0
        while cur:
            steps += 1
            if key == cur.key: return True, steps
            cur = cur.left if key < cur.key else cur.right
        return False, steps
    def inorder(self, n="root"):
        n = self.root if n == "root" else n
        return self.inorder(n.left) + [n.key] + self.inorder(n.right) if n else []
    def preorder(self, n="root"):
        n = self.root if n == "root" else n
        return [n.key] + self.preorder(n.left) + self.preorder(n.right) if n else []
    def postorder(self, n="root"):
        n = self.root if n == "root" else n
        return self.postorder(n.left) + self.postorder(n.right) + [n.key] if n else []
    def height(self, n="root"):
        n = self.root if n == "root" else n
        return 1 + max(self.height(n.left), self.height(n.right)) if n else 0

def task1():
    banner("TASK 1 - BST of product categories")
    cats = ["Electronics", "Books", "Toys", "Appliances", "Furniture", "Grocery", "Sports",
            "Beauty", "Automotive", "Clothing", "Garden", "Jewellery", "Mobiles", "Pharmacy", "Stationery"]
    t = BST()
    for c in cats: t.insert(c)
    print("Insertion order:", cats)
    print("Inorder   (sorted A-Z):", t.inorder())
    print("Preorder  (root first) :", t.preorder())
    print("Postorder (root last)  :", t.postorder())
    print("Tree height:", t.height())
    for q in ("Garden", "Laptops"):
        found, steps = t.search(q)
        print(f"search('{q}') -> {'FOUND' if found else 'NOT FOUND'} in {steps} comparisons")
    print("Complexity: insert/search O(h) - O(log n) when balanced, O(n) if input is sorted (degenerate tree).")

# --------------------------------------------------------------------------
# TASK 2 - Hash table with chaining vs built-in dict
# --------------------------------------------------------------------------
class ChainedHashTable:
    def __init__(self, size=8):
        self.size, self.count = size, 0
        self.buckets = [[] for _ in range(size)]
    def _hash(self, key):                                 # polynomial rolling hash
        h = 0
        for ch in key: h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return h
    def _idx(self, key): return self._hash(key) % self.size
    def put(self, key, val):
        b = self.buckets[self._idx(key)]
        for i, (k, _) in enumerate(b):
            if k == key: b[i] = (key, val); return
        b.append((key, val)); self.count += 1
        if self.count / self.size > 0.75: self._resize() # keep load factor <= 0.75
    def get(self, key):
        for k, v in self.buckets[self._idx(key)]:
            if k == key: return v
        return None
    def _resize(self):
        old = [kv for b in self.buckets for kv in b]
        self.size *= 2; self.count = 0
        self.buckets = [[] for _ in range(self.size)]
        for k, v in old: self.put(k, v)

def task2():
    banner("TASK 2 - Hash table with chaining vs built-in dict (SKU look-up)")
    # collision demo on a tiny fixed-size table (no resize) so the chain is visible
    demo = ChainedHashTable(size=5)
    skus = ["SKU-1001", "SKU-1002", "SKU-1003", "SKU-1004", "SKU-1005", "SKU-1006"]
    for s in skus:
        b = demo._idx(s)
        demo.buckets[b].append((s, f"product-{s[-4:]}"))
    print("Table size 5, six SKUs inserted:")
    for i, b in enumerate(demo.buckets):
        print(f"  bucket {i}: {[k for k, _ in b]}")
    coll = next((i, b) for i, b in enumerate(demo.buckets) if len(b) > 1)
    print(f"COLLISION: {[k for k, _ in coll[1]]} all hash to bucket {coll[0]} -> stored in a chain; "
          f"get('{coll[1][1][0]}') = {demo.get(coll[1][1][0])}")

    N = 100_000
    skus = [f"SKU-{i:06d}" for i in range(N)]
    probe = random.sample(skus, 100_000)
    ht = ChainedHashTable()
    s = time.perf_counter()
    for k in skus: ht.put(k, k[-6:])
    t_build_c = time.perf_counter() - s
    s = time.perf_counter()
    for k in probe: ht.get(k)
    t_look_c = time.perf_counter() - s
    d = {}
    s = time.perf_counter()
    for k in skus: d[k] = k[-6:]
    t_build_d = time.perf_counter() - s
    s = time.perf_counter()
    for k in probe: d.get(k)
    t_look_d = time.perf_counter() - s
    longest = max(len(b) for b in ht.buckets)
    print(f"\n100,000 SKUs  (final table size {ht.size}, load {ht.count/ht.size:.2f}, longest chain {longest})")
    print(f"  Custom chaining : build {t_build_c:.4f}s | 100,000 look-ups {t_look_c:.4f}s")
    print(f"  Built-in dict   : build {t_build_d:.4f}s | 100,000 look-ups {t_look_d:.4f}s")
    print(f"  dict is ~{t_look_c/t_look_d:.1f}x faster on look-ups (C implementation, open addressing).")
    print("Complexity: average O(1) put/get; worst case O(n) if all keys collide. Space O(n).")

# --------------------------------------------------------------------------
# TASK 3 - Microservice dependency graph
# --------------------------------------------------------------------------
def build_graph(edges):
    """edge (a, b) means 'a depends on b' -> b must be deployed BEFORE a."""
    g, nodes = {}, set()
    for a, b in edges:
        nodes |= {a, b}
    for n in nodes: g[n] = []
    for a, b in edges: g[b].append(a)                     # b -> a  (deploy b, then a)
    return g

def topo_bfs(g):                                          # Kahn's algorithm
    indeg = {n: 0 for n in g}
    for n in g:
        for m in g[n]: indeg[m] += 1
    q = deque(sorted(n for n in g if indeg[n] == 0))
    order = []
    while q:
        n = q.popleft(); order.append(n)
        for m in sorted(g[n]):
            indeg[m] -= 1
            if indeg[m] == 0: q.append(m)
    return order if len(order) == len(g) else None        # None => cycle

def topo_dfs(g):
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in g}; order = []; cycle = []
    def visit(n, path):
        color[n] = GREY
        for m in sorted(g[n]):
            if color[m] == GREY:
                cycle.extend(path[path.index(m):] + [m]) if m in path else cycle.extend([n, m]); return True
            if color[m] == WHITE and visit(m, path + [m]): return True
        color[n] = BLACK; order.append(n); return False
    for n in sorted(g):
        if color[n] == WHITE and visit(n, [n]): return None, cycle
    return order[::-1], []

def task3():
    banner("TASK 3 - Deployment order and circular-dependency detection")
    deps = [("cart", "pricing"), ("pricing", "inventory"), ("cart", "auth"),
            ("checkout", "cart"), ("checkout", "payment"), ("payment", "auth"),
            ("inventory", "database"), ("auth", "database"), ("search", "inventory")]
    print("Dependencies (service -> needs):")
    for a, b in deps: print(f"  {a} -> {b}")
    g = build_graph(deps)
    print("Adjacency (deploy-before):", {k: sorted(v) for k, v in sorted(g.items())})
    print("\nValid deployment order (BFS / Kahn):", topo_bfs(g))
    o, _ = topo_dfs(g)
    print("Valid deployment order (DFS)       :", o)

    bad = deps + [("database", "checkout")]               # database now needs checkout -> loop
    gb = build_graph(bad)
    print("\nAdd circular dependency: database -> checkout")
    print("BFS (Kahn):", topo_bfs(gb), " => None means a cycle blocks deployment")
    o, cyc = topo_dfs(gb)
    print("DFS cycle detected (each service needs the next):", " -> ".join(reversed(cyc)) if cyc else None)
    print("Complexity: O(V + E) time and O(V) space for both BFS and DFS.")

# --------------------------------------------------------------------------
# TASK 4 - Sliding window: busiest 3-hour window
# --------------------------------------------------------------------------
def busiest_window(rpm_per_hour, k=3):
    if len(rpm_per_hour) < k: return None
    cur = best = sum(rpm_per_hour[:k]); start = 0
    for i in range(k, len(rpm_per_hour)):
        cur += rpm_per_hour[i] - rpm_per_hour[i - k]      # slide: add new, drop old
        if cur > best: best, start = cur, i - k + 1
    return start, best

def task4():
    banner("TASK 4 - Busiest continuous 3-hour window (sliding window)")
    rpm = [random.randint(200, 900) for _ in range(24)]
    rpm[18:21] = [2100, 2600, 2300]                       # evening peak
    print("Requests per minute (avg) for hours 0-23:\n ", rpm)
    s, total = busiest_window(rpm)
    print(f"Busiest window: {s:02d}:00-{s+3:02d}:00 with sum {total} (avg {total/3:.1f} rpm per hour)")
    print(f"Brute-force check: {max(range(22), key=lambda i: sum(rpm[i:i+3]))} == {s}")
    print("Complexity: O(n) time, O(1) space (brute force re-summing is O(n*k)).")

# --------------------------------------------------------------------------
# TASK 5 - Two pointers: pairs summing to gift-card value
# --------------------------------------------------------------------------
def pairs_with_sum(vals, target):
    i, j, out = 0, len(vals) - 1, []
    while i < j:
        s = vals[i] + vals[j]
        if s == target:
            out.append((vals[i], vals[j]))
            i += 1; j -= 1
            while i < j and vals[i] == vals[i - 1]: i += 1   # skip duplicate pairs
            while i < j and vals[j] == vals[j + 1]: j -= 1
        elif s < target: i += 1
        else: j -= 1
    return out

def task5():
    banner("TASK 5 - Two pointers: pairs that add to the gift-card value")
    orders = [150, 250, 400, 500, 500, 650, 750, 800, 900, 1000, 1200, 1500]
    for target in (1250, 1000, 5000):
        print(f"target={target}: {pairs_with_sum(orders, target)}")
    print("Empty list:", pairs_with_sum([], 100))
    print("Complexity: O(n) time, O(1) extra space (needs sorted input; brute force is O(n^2)).")

# --------------------------------------------------------------------------
def decision_table():
    banner("DECISION TABLE")
    rows = [
        ("Browse/search categories in order", "Binary Search Tree", "Sorted traversal + O(log n) search when balanced"),
        ("Instant SKU look-up", "Hash table (chaining) / dict", "Average O(1) get/put; chaining resolves collisions"),
        ("Deployment ordering", "Directed graph + BFS/DFS topological sort", "Models dependencies; detects cycles in O(V+E)"),
        ("Busiest 3-hour window", "Sliding window", "Reuses previous sum: O(n) instead of O(n*k)"),
        ("Pairs summing to gift value", "Two pointers on sorted list", "O(n) with O(1) space instead of O(n^2)"),
    ]
    print(f"{'Problem':<34}{'Structure / pattern':<42}Reason")
    for r in rows: print(f"{r[0]:<34}{r[1]:<42}{r[2]}")

if __name__ == "__main__":
    task1(); task2(); task3(); task4(); task5(); decision_table()
