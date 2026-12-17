"""
Python Track - Day 1 | Set 2 - Retail Banking Transaction Review
1 Binary vs linear search (best/avg/worst)   2 Insertion vs merge sort + stability
3 Duplicate postings (60 s)                  4 Queue & Stack from scratch
5 Divide-and-conquer min/max vs brute force
"""
import random, time
from datetime import datetime

random.seed(11)
def banner(t): print("\n" + "=" * 74 + f"\n{t}\n" + "=" * 74)
def timeit(fn, *a, **k):
    s = time.perf_counter(); r = fn(*a, **k); return r, time.perf_counter() - s

# ---------------------------------------------------------------- TASK 1
def binary_search(a, t):
    lo, hi, c = 0, len(a) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2; c += 1
        if a[mid] == t: return mid, c
        if a[mid] < t: lo = mid + 1
        else: hi = mid - 1
    return -1, c

def linear_search(a, t):
    c = 0
    for i, v in enumerate(a):
        c += 1
        if v == t: return i, c
    return -1, c

def task1():
    banner("TASK 1 - Searching 100,000 sorted transaction IDs: comparison counts")
    n = 100_000
    ids = sorted(random.sample(range(10_000_000, 99_999_999), n))
    # binary: exhaustive over every successful search
    counts = [binary_search(ids, t)[1] for t in ids]
    best_b, worst_b, avg_b = min(counts), max(counts), sum(counts) / n
    miss = [binary_search(ids, t)[1] for t in (ids[0] - 1, ids[-1] + 1, ids[n // 2] + 1)]
    # linear: best = first element, worst = last element, average = (n+1)/2 (verified on a sample)
    best_l = linear_search(ids, ids[0])[1]; worst_l = linear_search(ids, ids[-1])[1]
    sample = random.sample(ids, 500)
    avg_l = sum(linear_search(ids, t)[1] for t in sample) / 500
    print(f"{'Case':<26}{'Binary search':>16}{'Linear search':>16}")
    print(f"{'Best (target found first)':<26}{best_b:>16}{best_l:>16}")
    print(f"{'Average (successful)':<26}{avg_b:>16.2f}{avg_l:>16.1f}   (theory linear (n+1)/2 = {(n+1)/2:.1f})")
    print(f"{'Worst':<26}{worst_b:>16}{worst_l:>16}")
    print(f"Unsuccessful binary searches took {miss} comparisons; floor(log2 n)+1 = 17 is the ceiling.")
    targets = [random.choice(ids) for _ in range(1000)]
    _, tl = timeit(lambda: [linear_search(ids, t) for t in targets])
    _, tb = timeit(lambda: [binary_search(ids, t) for t in targets])
    print(f"1,000 look-ups: linear {tl:.4f}s | binary {tb:.4f}s | binary ~{tl/tb:,.0f}x faster")
    print("Binary search requires sorted data; it halves the search range each step -> O(log n).")

# ---------------------------------------------------------------- TASK 2
def insertion_sort(a, key):
    a = a[:]
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):      # strict '>' => equal keys never jump over each other
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return a

def merge_sort(a, key):
    if len(a) <= 1: return a
    m = len(a) // 2
    L, R = merge_sort(a[:m], key), merge_sort(a[m:], key)
    i = j = 0; out = []
    while i < len(L) and j < len(R):
        if key(L[i]) <= key(R[j]): out.append(L[i]); i += 1   # '<=' takes left first => stable
        else: out.append(R[j]); j += 1
    return out + L[i:] + R[j:]

def selection_sort(a, key):                         # deliberately UNSTABLE, used only to show the risk
    a = a[:]
    for i in range(len(a)):
        m = min(range(i, len(a)), key=lambda x: key(a[x]))
        a[i], a[m] = a[m], a[i]
    return a

def show_statement(title, rows):
    print(title); bal = 0; overdraft = False
    print(f"  {'Time':<10}{'Description':<22}{'Amount':>9}{'Balance':>10}")
    for r in rows:
        bal += r["amt"]; flag = "  <-- OVERDRAWN" if bal < 0 else ""
        print(f"  {r['ts'][11:]:<10}{r['desc']:<22}{r['amt']:>9}{bal:>10}{flag}")

def task2():
    banner("TASK 2 - Statement sorted by posting date: insertion sort vs merge sort")
    raw = [
        {"ts": "2026-10-14 10:15:00", "desc": "Cash deposit",        "amt": 2000},
        {"ts": "2026-10-14 10:15:00", "desc": "Cheque payment",      "amt": -6500},
        {"ts": "2026-10-14 10:15:00", "desc": "Service fee",         "amt": -50},
        {"ts": "2026-10-14 09:00:00", "desc": "Salary credit",       "amt": 5000},
        {"ts": "2026-10-14 11:30:00", "desc": "Card purchase",       "amt": -300},
    ]
    k = lambda r: r["ts"]
    ins, mrg, sel = insertion_sort(raw, k), merge_sort(raw, k), selection_sort(raw, k)
    print("Posting order received (unsorted):", [r["desc"] for r in raw])
    show_statement("\nInsertion sort (stable):", ins)
    show_statement("\nMerge sort (stable):", mrg)
    show_statement("\nSelection sort (UNSTABLE, for comparison):", sel)
    print(f"\nInsertion == Merge: {ins == mrg}")
    print("Stability = records with equal keys keep their original relative order.\n"
          "Three transactions share 10:15:00. The stable sorts keep Deposit -> Cheque -> Fee, so the balance "
          "never goes negative. The unstable sort moved the deposit behind the cheque, so the customer's "
          "statement shows a false overdraft and a wrong fee-trigger. With ties on a timestamp, only a stable "
          "sort preserves the true posting sequence.")
    big = [{"ts": f"2026-10-14 {random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}",
            "desc": f"T{i}", "amt": i} for i in range(4000)]
    a, t1 = timeit(insertion_sort, big, k); b, t2 = timeit(merge_sort, big, k); c, t3 = timeit(sorted, big, key=k)
    print(f"\nTiming on 4,000 postings: insertion {t1:.3f}s | merge {t2:.4f}s | built-in {t3:.4f}s | all equal: {a == b == c}")
    print("Insertion sort: best O(n) (already sorted), average/worst O(n^2), space O(1), stable.\n"
          "Merge sort: O(n log n) in all cases, space O(n), stable.")

# ---------------------------------------------------------------- TASK 3
def find_duplicates(txns, window=60):
    txns = sorted(txns, key=lambda t: t["ts"])            # time order
    last, dups = {}, []                                    # key -> last timestamp seen
    for t in txns:
        key = (t["account"], t["amount"], t["merchant"])
        if key in last and t["ts"] - last[key] <= window:
            dups.append((key, t["id"]))
        last[key] = t["ts"]
    return dups

def brute_duplicates(txns, window=60):
    txns = sorted(txns, key=lambda t: t["ts"]); out = []
    for j, t in enumerate(txns):
        for i in range(j - 1, -1, -1):
            if t["ts"] - txns[i]["ts"] > window: break
            u = txns[i]
            if (u["account"], u["amount"], u["merchant"]) == (t["account"], t["amount"], t["merchant"]):
                out.append(((t["account"], t["amount"], t["merchant"]), t["id"])); break
    return out

def task3():
    banner("TASK 3 - Duplicate postings (same account, amount, merchant within 60 seconds)")
    merchants = [f"MERCH-{i:02d}" for i in range(40)]
    txns = [{"id": i, "account": random.randint(10_000, 99_999), "amount": round(random.uniform(10, 25_000), 2),
             "merchant": random.choice(merchants), "ts": random.randint(0, 86_399)} for i in range(100_000)]
    injected = 0
    for src in random.sample(txns[:100_000], 200):
        txns.append({"id": len(txns), "account": src["account"], "amount": src["amount"],
                     "merchant": src["merchant"], "ts": src["ts"] + random.randint(0, 60)}); injected += 1
    d, t = timeit(find_duplicates, txns)
    print(f"Transactions: {len(txns)} | injected duplicates: {injected} | flagged: {len(d)} | time {t:.3f}s")
    for key, tid in d[:3]: print(f"  txn {tid} duplicates an earlier posting: account={key[0]}, amount={key[1]}, merchant={key[2]}")
    sub = txns[:3000] + [x for x in txns[100_000:] if x["id"] < 100_000 + 5][:5]
    print(f"Cross-check vs brute force on a subset: {sorted(find_duplicates(sub)) == sorted(brute_duplicates(sub))}")
    print("Data structure: hash map (dict) keyed by (account, amount, merchant) storing the last timestamp.\n"
          "A duplicate is a key already present whose last timestamp is <= 60 s ago. One pass after sorting by time.\n"
          "Complexity: O(n) for the scan, O(n log n) if sorting is needed, O(n) space. Brute force is O(n^2).")

# ---------------------------------------------------------------- TASK 4
class Stack:
    class _N:
        __slots__ = ("v", "nxt")
        def __init__(s, v, n): s.v, s.nxt = v, n
    def __init__(self): self.top = None; self.n = 0
    def push(self, v): self.top = Stack._N(v, self.top); self.n += 1
    def pop(self):
        if not self.top: raise IndexError("stack is empty")
        v = self.top.v; self.top = self.top.nxt; self.n -= 1; return v
    def peek(self):
        if not self.top: raise IndexError("stack is empty")
        return self.top.v
    def is_empty(self): return self.top is None
    def __len__(self): return self.n

class Queue:
    """Circular array that doubles when full - enqueue/dequeue O(1) amortised."""
    def __init__(self, cap=4): self.buf = [None] * cap; self.head = 0; self.n = 0
    def enqueue(self, v):
        if self.n == len(self.buf):
            nb = [None] * (2 * len(self.buf))
            for i in range(self.n): nb[i] = self.buf[(self.head + i) % len(self.buf)]
            self.buf, self.head = nb, 0
        self.buf[(self.head + self.n) % len(self.buf)] = v; self.n += 1
    def dequeue(self):
        if self.n == 0: raise IndexError("queue is empty")
        v = self.buf[self.head]; self.buf[self.head] = None
        self.head = (self.head + 1) % len(self.buf); self.n -= 1; return v
    def peek(self):
        if self.n == 0: raise IndexError("queue is empty")
        return self.buf[self.head]
    def is_empty(self): return self.n == 0
    def __len__(self): return self.n

def task4():
    banner("TASK 4 - Queue (manual-review backlog) and Stack (reverse last adjustment)")
    q = Queue()
    cases = ["TXN-9001 (large transfer)", "TXN-9002 (foreign card)", "TXN-9003 (duplicate?)",
             "TXN-9004 (limit breach)", "TXN-9005 (new payee)", "TXN-9006 (chargeback)"]
    print("Manual-review backlog - first in, first out (queue grew from capacity 4 to", end=" ")
    for c in cases: q.enqueue(c)
    print(f"{len(q.buf)})")
    print("  Next to review:", q.peek())
    for _ in range(3): print("  Reviewed:", q.dequeue())
    q.enqueue("TXN-9007 (late arrival)")
    while not q.is_empty(): print("  Reviewed:", q.dequeue())
    try: q.dequeue()
    except IndexError as e: print("  Edge case ->", e)

    print("\nBalance adjustments - 'reverse last adjustment' (stack, last in first out)")
    balance, st = 10_000, Stack()
    for reason, amt in [("Interest credit", 120), ("Penalty fee", -500), ("Goodwill refund", 250)]:
        st.push((reason, amt)); balance += amt; print(f"  applied {reason:<16}{amt:>6} -> balance {balance}")
    while not st.is_empty():
        reason, amt = st.pop(); balance -= amt; print(f"  REVERSED {reason:<16}{-amt:>6} -> balance {balance}")
    try: st.pop()
    except IndexError as e: print("  Edge case ->", e)
    print("Queue: FIFO fairness for review cases. Stack: LIFO because only the most recent adjustment may be undone. "
          "All operations O(1); space O(n).")

# ---------------------------------------------------------------- TASK 5
def min_max_dc(a, lo, hi, cnt):
    if lo == hi: return a[lo], a[lo]
    if hi == lo + 1:
        cnt[0] += 1
        return (a[lo], a[hi]) if a[lo] < a[hi] else (a[hi], a[lo])
    mid = (lo + hi) // 2
    lmin, lmax = min_max_dc(a, lo, mid, cnt); rmin, rmax = min_max_dc(a, mid + 1, hi, cnt)
    cnt[0] += 2
    return (lmin if lmin < rmin else rmin), (lmax if lmax > rmax else rmax)

def min_max_brute(a):
    lo = hi = a[0]; c = 0
    for x in a[1:]:
        c += 1
        if x < lo: lo = x
        c += 1
        if x > hi: hi = x
    return lo, hi, c

def task5():
    banner("TASK 5 - Highest and lowest transaction amount: divide and conquer vs brute force")
    small = [450.0, 120.5, 980.0, 15.25, 760.0, 3300.0, 210.0, 87.0]
    cnt = [0]; print(f"Sample {small} -> D&C {min_max_dc(small, 0, len(small)-1, cnt)}, comparisons {cnt[0]} "
                     f"| brute {min_max_brute(small)[:2]}, comparisons {min_max_brute(small)[2]}")
    amounts = [round(random.uniform(1, 999_999), 2) for _ in range(100_000)]
    cnt = [0]; (dmin, dmax), td = timeit(min_max_dc, amounts, 0, len(amounts) - 1, cnt)
    bmin, bmax, bc = min_max_brute(amounts)
    _, tb = timeit(min_max_brute, amounts)
    print(f"\n100,000 amounts: D&C min={dmin} max={dmax} comparisons={cnt[0]:,} time {td:.4f}s")
    print(f"                 brute min={bmin} max={bmax} comparisons={bc:,} time {tb:.4f}s")
    print(f"Results match: {(dmin, dmax) == (bmin, bmax) == (min(amounts), max(amounts))}")
    saved = 100 * (1 - cnt[0] / bc)
    print(f"Comparisons: D&C {cnt[0]:,} vs brute 2(n-1) = {bc:,} ({saved:.0f}% fewer). D&C needs 3n/2 - 2 comparisons "
          f"when n is a power of two; a little more here because 100,000 splits into odd-sized halves.\n"
          "Both are O(n) time; D&C uses O(log n) recursion stack. In Python the extra function calls make "
          "D&C slower in wall-clock time even though it makes fewer comparisons.")

def complexity_table():
    banner("COMPLEXITY TABLE")
    rows = [("Binary search", "O(1)", "O(log n)", "O(log n)", "O(1)", "sorted data, O(log n) look-up"),
            ("Linear search", "O(1)", "O(n)", "O(n)", "O(1)", "no preparation, tiny data"),
            ("Insertion sort", "O(n)", "O(n^2)", "O(n^2)", "O(1)", "stable, good for tiny/nearly sorted"),
            ("Merge sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)", "stable, guaranteed speed"),
            ("Hash-map duplicate scan", "O(n)", "O(n)", "O(n) *", "O(n)", "O(1) key look-up"),
            ("Queue / Stack ops", "O(1)", "O(1)", "O(1)", "O(n)", "FIFO review / LIFO undo"),
            ("Min-max D&C / brute", "O(n)", "O(n)", "O(n)", "O(log n) / O(1)", "3n/2 vs 2n comparisons")]
    print(f"{'Algorithm':<26}{'Best':<12}{'Average':<12}{'Worst':<12}{'Space':<17}Why")
    for r in rows: print(f"{r[0]:<26}{r[1]:<12}{r[2]:<12}{r[3]:<12}{r[4]:<17}{r[5]}")
    print("* hash worst case O(n) per operation only if every key collides; average O(1).")

if __name__ == "__main__":
    task1(); task2(); task3(); task4(); task5(); complexity_table()
