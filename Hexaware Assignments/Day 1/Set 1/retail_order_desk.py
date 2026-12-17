"""
Python Track - Day 1 | Set 1 - Retail Order Desk
Tasks: 1 Search  2 Sorting  3 Duplicate detection  4 Stack & Queue  5 Greedy vs DP
"""
import csv, random, time, bisect
from collections import deque, defaultdict
from datetime import datetime, timedelta

random.seed(42)
CSV_FILE = "orders.csv"

def banner(t):
    print("\n" + "=" * 72 + f"\n{t}\n" + "=" * 72)

def timeit(fn, *a, **k):
    s = time.perf_counter(); r = fn(*a, **k)
    return r, time.perf_counter() - s

def generate_orders(n=50_000, path=CSV_FILE):
    base = datetime(2026, 10, 14, 0, 0, 0)
    rows = []
    for i in range(1, n + 1):
        rows.append([i, random.randint(1000, 9000),
                     round(random.uniform(50, 5000), 2),
                     (base + timedelta(seconds=i * 1.7)).strftime("%Y-%m-%d %H:%M:%S")])
    # inject duplicate submissions: same customer + amount, a few seconds later
    for _ in range(150):
        src = random.choice(rows[:-1])
        t = datetime.strptime(src[3], "%Y-%m-%d %H:%M:%S")
        # keep the duplicate inside the same minute
        t2 = t.replace(second=min(59, t.second + random.randint(0, 5)))
        rows.append([len(rows) + 1, src[1], src[2], t2.strftime("%Y-%m-%d %H:%M:%S")])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["orderId", "customerId", "amount", "createdAt"])
        w.writerows(rows)

def load_orders(path=CSV_FILE):
    out = []
    with open(path) as f:
        for r in csv.DictReader(f):
            out.append({"orderId": int(r["orderId"]), "customerId": int(r["customerId"]),
                        "amount": float(r["amount"]), "createdAt": r["createdAt"]})
    return out

def linear_search(data, target):
    comps = 0
    for i, o in enumerate(data):
        comps += 1
        if o["orderId"] == target:
            return i, comps
    return -1, comps

def binary_search(data, target):
    lo, hi, comps = 0, len(data) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        comps += 1
        if data[mid]["orderId"] == target:
            return mid, comps
        if data[mid]["orderId"] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, comps

def task1(orders):
    banner("TASK 1 - Linear search vs Binary search (orders sorted by orderId)")
    orders_sorted = sorted(orders, key=lambda o: o["orderId"])   # binary search precondition
    n = len(orders_sorted)
    print(f"Records loaded: {n}")
    for tgt in (1, n // 2, n, n + 999):
        i1, c1 = linear_search(orders_sorted, tgt)
        i2, c2 = binary_search(orders_sorted, tgt)
        print(f"orderId={tgt:>6}: linear idx={i1:>6} comps={c1:>6} | binary idx={i2:>6} comps={c2:>3}")
    targets = [random.randint(1, n) for _ in range(1000)]
    _, tl = timeit(lambda: [linear_search(orders_sorted, t) for t in targets])
    _, tb = timeit(lambda: [binary_search(orders_sorted, t) for t in targets])
    print(f"\n1,000 random look-ups -> linear: {tl:.4f}s | binary: {tb:.4f}s | speed-up ~{tl/tb:,.0f}x")
    print("Explanation: linear search inspects ~n/2 = 25,000 records on average (O(n)); binary search halves "
          "the range each step so it needs at most ceil(log2(50,000)) = 16 comparisons (O(log n)). "
          "Cost of binary search: data must be sorted first (O(n log n), paid once).")

def bubble_sort_desc(a, trace_passes=0):
    a = a[:]; n = len(a)
    for p in range(n - 1):
        swapped = False
        for j in range(n - 1 - p):
            if a[j] < a[j + 1]:                       # descending
                a[j], a[j + 1] = a[j + 1], a[j]; swapped = True
        if p < trace_passes:
            print(f"  After pass {p+1}: {a}")
        if not swapped:
            break
    return a

def merge_sort_desc(a):
    if len(a) <= 1:
        return a
    m = len(a) // 2
    L, R = merge_sort_desc(a[:m]), merge_sort_desc(a[m:])
    i = j = 0; out = []
    while i < len(L) and j < len(R):
        if L[i] >= R[j]:                              # >= keeps it stable
            out.append(L[i]); i += 1
        else:
            out.append(R[j]); j += 1
    out.extend(L[i:]); out.extend(R[j:])
    return out

def task2(orders):
    banner("TASK 2 - Sorting orders by amount (descending)")
    sample = [450, 120, 980, 300, 760, 210]
    print(f"Paper-trace input: {sample}")
    print("Bubble sort (O(n^2)) - first three passes (largest amount 'bubbles' to the front):")
    bubble_sort_desc(sample, trace_passes=3)
    print("Merge sort (O(n log n)) - split/merge trace:")
    def traced(a, d=0):
        pad = "  " * (d + 1)
        if len(a) <= 1:
            return a
        m = len(a) // 2
        print(f"{pad}split {a} -> {a[:m]} | {a[m:]}")
        r = merge_sort_desc.__wrapped__(traced(a[:m], d + 1), traced(a[m:], d + 1))
        print(f"{pad}merge -> {r}")
        return r
    def _merge(L, R):
        i = j = 0; out = []
        while i < len(L) and j < len(R):
            if L[i] >= R[j]: out.append(L[i]); i += 1
            else: out.append(R[j]); j += 1
        return out + L[i:] + R[j:]
    merge_sort_desc.__wrapped__ = _merge
    traced(sample)

    amounts = [o["amount"] for o in orders[:10_000]]
    b, tb = timeit(bubble_sort_desc, amounts)
    m, tm = timeit(merge_sort_desc, amounts)
    s, ts = timeit(sorted, amounts, reverse=True)
    print(f"\nBenchmark on 10,000 records:")
    print(f"  Bubble sort  O(n^2)      : {tb:8.4f}s")
    print(f"  Merge sort   O(n log n)  : {tm:8.4f}s")
    print(f"  Built-in sorted (Timsort): {ts:8.4f}s")
    print(f"  All three agree: {b == m == s}")
    top5 = sorted(orders[:10_000], key=lambda o: o["amount"], reverse=True)[:5]
    print("  Top-5 dispatch ranking:", [(o["orderId"], o["amount"]) for o in top5])

def find_duplicates(orders):
    seen = {}                       # key -> first orderId ; O(1) average look-up
    dups = []
    for o in orders:
        key = (o["customerId"], o["amount"], o["createdAt"][:16])   # truncate to YYYY-MM-DD HH:MM
        if key in seen:
            dups.append((seen[key], o["orderId"], key))
        else:
            seen[key] = o["orderId"]
    return dups

def task3(orders):
    banner("TASK 3 - Duplicate order detection (hash map)")
    dups, t = timeit(find_duplicates, orders)
    print(f"Scanned {len(orders)} orders in {t:.4f}s -> {len(dups)} duplicates flagged")
    for first, dup, key in dups[:5]:
        print(f"  order {dup} duplicates order {first}  (customer={key[0]}, amount={key[1]}, minute={key[2]})")
    print("Complexity: Time O(n) - one pass, O(1) average dict insert/look-up. "
          "Space O(n) - dictionary of up to n keys.\n"
          "A nested-loop comparison would be O(n^2) = ~2.5 billion comparisons for 50,000 orders.")


class Stack:
    """LIFO using a dynamic array. push/pop/peek are O(1) amortised."""
    def __init__(self): self._d = []
    def push(self, x): self._d.append(x)
    def pop(self):
        if self.is_empty(): raise IndexError("pop from empty stack")
        return self._d.pop()
    def peek(self):
        if self.is_empty(): raise IndexError("peek at empty stack")
        return self._d[-1]
    def is_empty(self): return not self._d
    def __len__(self): return len(self._d)

class _Node:
    __slots__ = ("val", "next")
    def __init__(self, v): self.val = v; self.next = None

class Queue:
    """FIFO using a singly linked list with head/tail pointers: enqueue/dequeue O(1)."""
    def __init__(self): self.head = self.tail = None; self._n = 0
    def enqueue(self, x):
        n = _Node(x)
        if self.tail: self.tail.next = n
        else: self.head = n
        self.tail = n; self._n += 1
    def dequeue(self):
        if self.head is None: raise IndexError("dequeue from empty queue")
        v = self.head.val; self.head = self.head.next
        if self.head is None: self.tail = None
        self._n -= 1
        return v
    def is_empty(self): return self._n == 0
    def __len__(self): return self._n

def task4():
    banner("TASK 4 - Stack (undo order edit) and Queue (dispatch line)")
    print("-- Custom Stack: undo last order edit --")
    order = {"orderId": 101, "amount": 500.0, "status": "NEW"}
    undo = Stack()
    for field, val in [("amount", 650.0), ("status", "PACKED"), ("amount", 700.0)]:
        undo.push((field, order[field])); order[field] = val
        print(f"  edit {field} -> {val}   state={order}")
    while not undo.is_empty():
        field, old = undo.pop(); order[field] = old
        print(f"  UNDO restore {field} = {old}   state={order}")

    print("\n-- Custom Queue: dispatch line (FIFO) --")
    q = Queue()
    for oid in (201, 202, 203, 204): q.enqueue(oid); print(f"  enqueue {oid}")
    while not q.is_empty(): print(f"  dispatch {q.dequeue()}  (remaining {len(q)})")

    N = 100_000
    def bench_stack(s, push, pop):
        for i in range(N): push(s, i)
        for _ in range(N): pop(s)
    def bench_queue(q_, enq, deq):
        for i in range(N): enq(q_, i)
        for _ in range(N): deq(q_)
    _, ts_c = timeit(bench_stack, Stack(), lambda s, x: s.push(x), lambda s: s.pop())
    _, ts_b = timeit(bench_stack, [], lambda s, x: s.append(x), lambda s: s.pop())
    _, tq_c = timeit(bench_queue, Queue(), lambda q_, x: q_.enqueue(x), lambda q_: q_.dequeue())
    _, tq_d = timeit(bench_queue, deque(), lambda q_, x: q_.append(x), lambda q_: q_.popleft())
    _, tq_l = timeit(bench_queue, [], lambda q_, x: q_.append(x), lambda q_: q_.pop(0))
    print(f"\nBenchmark ({N:,} push/pop each):")
    print(f"  Stack  custom class : {ts_c:.4f}s | built-in list        : {ts_b:.4f}s")
    print(f"  Queue  custom linked: {tq_c:.4f}s | collections.deque    : {tq_d:.4f}s | list.pop(0): {tq_l:.4f}s")
    print("Observation: built-ins are faster (C implementation, no Python method-call overhead). "
          "list.pop(0) is O(n) because every element shifts - never use it as a queue; deque.popleft() is O(1).")

def greedy_change(amount, denoms):
    res = {}
    for d in sorted(denoms, reverse=True):
        if amount >= d:
            res[d], amount = divmod(amount, d)
    return res if amount == 0 else None

def dp_change(amount, denoms):
    INF = float("inf")
    dp = [0] + [INF] * amount
    pick = [-1] * (amount + 1)
    for a in range(1, amount + 1):
        for d in denoms:
            if d <= a and dp[a - d] + 1 < dp[a]:
                dp[a] = dp[a - d] + 1; pick[a] = d
    if dp[amount] == INF: return None
    res = {}
    while amount > 0:
        res[pick[amount]] = res.get(pick[amount], 0) + 1; amount -= pick[amount]
    return res

def task5():
    banner("TASK 5 - Minimum notes/coins for a refund (Greedy vs DP)")
    inr = [2000, 500, 200, 100, 50, 20, 10, 5, 2, 1]
    for amt in (3786, 1499):
        g = greedy_change(amt, inr)
        print(f"INR denominations, refund {amt}: greedy -> {g}  (notes/coins = {sum(g.values())})")
    print("Greedy happens to be optimal here because the Indian denomination set is a 'canonical' coin system.")
    bad = [1, 3, 4]; amt = 6
    g, d = greedy_change(amt, bad), dp_change(amt, bad)
    print(f"\nFailure case: denominations {bad}, refund {amt}")
    print(f"  Greedy -> {g}  = {sum(g.values())} coins (4+1+1)")
    print(f"  DP     -> {d}  = {sum(d.values())} coins (3+3)  <-- optimal")
    bad2 = [1, 5, 10, 12]; amt2 = 15
    g2, d2 = greedy_change(amt2, bad2), dp_change(amt2, bad2)
    print(f"Another: {bad2}, refund {amt2}: greedy {sum(g2.values())} coins {g2} vs DP {sum(d2.values())} coins {d2}")
    print("Complexity: Greedy O(k log k) time (k denominations), O(1) space, but not always optimal. "
          "DP O(amount x k) time, O(amount) space, always optimal.")

if __name__ == "__main__":
    generate_orders()
    orders = load_orders()
    task1(orders)
    task2(orders)
    task3(orders)
    task4()
    task5()
