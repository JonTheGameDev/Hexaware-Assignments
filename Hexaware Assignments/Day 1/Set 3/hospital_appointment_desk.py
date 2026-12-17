"""
Python Track - Day 1 | Set 3 - Hospital Appointment Desk
1 Linear vs binary search (20,000 patients)   2 Selection sort vs quick sort (urgency, arrival)
3 Double-booking detection                    4 Queue (walk-in tokens) & Stack (recent patients)
5 Dynamic programming: max appointments in a shift (greedy comparison)
"""
import random, time, itertools
from bisect import bisect_right

random.seed(5)
def banner(t): print("\n" + "=" * 74 + f"\n{t}\n" + "=" * 74)
def timeit(fn, *a, **k):
    s = time.perf_counter(); r = fn(*a, **k); return r, time.perf_counter() - s
def hhmm(m): return f"{m // 60:02d}:{m % 60:02d}"

# ---------------------------------------------------------------- TASK 1
def linear_search(recs, pid):
    for i, r in enumerate(recs):
        if r["patientId"] == pid: return i
    return -1

def binary_search(recs, pid):
    lo, hi = 0, len(recs) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        v = recs[mid]["patientId"]
        if v == pid: return mid
        if v < pid: lo = mid + 1
        else: hi = mid - 1
    return -1

def task1():
    banner("TASK 1 - Patient look-up: linear vs binary search (20,000 records)")
    ids = sorted(random.sample(range(100_000, 999_999), 20_000))
    recs = [{"patientId": i, "name": f"Patient-{i}", "dept": random.choice(["OPD", "Cardio", "Ortho", "ENT"])} for i in ids]
    for label, pid in (("first record", ids[0]), ("middle record", ids[10_000]), ("last record", ids[-1]), ("missing ID", 5)):
        print(f"  {label:<14}: linear idx {linear_search(recs, pid):>6} | binary idx {binary_search(recs, pid):>6}")
    targets = [random.choice(ids) for _ in range(1000)]
    _, tl = timeit(lambda: [linear_search(recs, t) for t in targets])
    _, tb = timeit(lambda: [binary_search(recs, t) for t in targets])
    assert all(linear_search(recs, t) == binary_search(recs, t) for t in targets[:100])
    print(f"\n1,000 look-ups -> linear {tl:.4f}s | binary {tb:.4f}s | binary ~{tl/tb:,.0f}x faster")
    print("Why: linear search checks ~10,000 records per look-up on average (O(n)); binary search needs at most "
          "15 steps (log2 20,000 = 14.3, so O(log n)). Binary search requires the roster to stay sorted by patient ID.")

# ---------------------------------------------------------------- TASK 2
URG = {1: "Critical", 2: "Urgent", 3: "Semi-urgent", 4: "Routine"}

def selection_sort(a, key):
    a = a[:]; swaps = comps = 0
    for i in range(len(a) - 1):
        m = i
        for j in range(i + 1, len(a)):
            comps += 1
            if key(a[j]) < key(a[m]): m = j
        if m != i: a[i], a[m] = a[m], a[i]; swaps += 1
    return a, swaps, comps

def quick_sort(a, key):
    a = a[:]; st = {"swaps": 0, "comps": 0}
    def part(lo, hi):
        r = random.randint(lo, hi)
        if r != hi: a[r], a[hi] = a[hi], a[r]; st["swaps"] += 1
        pivot = key(a[hi]); i = lo
        for j in range(lo, hi):
            st["comps"] += 1
            if key(a[j]) < pivot:
                if i != j: a[i], a[j] = a[j], a[i]; st["swaps"] += 1
                i += 1
        if i != hi: a[i], a[hi] = a[hi], a[i]; st["swaps"] += 1
        return i
    def qs(lo, hi):
        while lo < hi:
            p = part(lo, hi)
            if p - lo < hi - p: qs(lo, p - 1); lo = p + 1     # recurse on the smaller side
            else: qs(p + 1, hi); hi = p - 1
    qs(0, len(a) - 1)
    return a, st["swaps"], st["comps"]

def task2():
    banner("TASK 2 - Sort by urgency, then arrival time: selection sort vs quick sort")
    key = lambda x: (x["urgency"], x["arrival"])
    # typed paper trace of selection sort on 6 appointments
    sample = [("P1", 3, "09:20"), ("P2", 1, "09:45"), ("P3", 4, "08:50"),
              ("P4", 2, "09:05"), ("P5", 1, "09:10"), ("P6", 3, "08:30")]
    arr = [{"name": n, "urgency": u, "arrival": a} for n, u, a in sample]
    show = lambda L: "[" + ", ".join(f"{x['name']}({x['urgency']},{x['arrival']})" for x in L) + "]"
    print("PAPER TRACE - selection sort on (name, urgency, arrival); smaller (urgency, arrival) goes first")
    print("  Start :", show(arr))
    for i in range(len(arr) - 1):
        m = min(range(i, len(arr)), key=lambda x: key(arr[x]))
        note = f"minimum of positions {i+1}-{len(arr)} is {arr[m]['name']} -> " + (f"swap with position {i+1}" if m != i else "already in place, no swap")
        if m != i: arr[i], arr[m] = arr[m], arr[i]
        print(f"  Pass {i+1}: {note}\n          {show(arr)}")
    print("  Result : critical first, ties broken by earlier arrival.")

    n = 5000
    arrivals = random.sample(range(8 * 3600, 18 * 3600), n)          # unique arrival seconds
    appts = [{"id": i, "urgency": random.choices([1, 2, 3, 4], [0.05, 0.2, 0.35, 0.4])[0], "arrival": arrivals[i]} for i in range(n)]
    (s_out, s_sw, s_cp), s_t = timeit(selection_sort, appts, key)
    (q_out, q_sw, q_cp), q_t = timeit(quick_sort, appts, key)
    b_out, b_t = timeit(sorted, appts, key=key)
    print(f"\nBenchmark on {n:,} appointments (correct vs built-in: selection {s_out == b_out}, quick {q_out == b_out})")
    print(f"  {'Algorithm':<16}{'Swaps':>10}{'Comparisons':>14}{'Time (s)':>11}")
    print(f"  {'Selection sort':<16}{s_sw:>10,}{s_cp:>14,}{s_t:>11.4f}")
    print(f"  {'Quick sort':<16}{q_sw:>10,}{q_cp:>14,}{q_t:>11.4f}")
    print(f"  {'Built-in sorted':<16}{'-':>10}{'-':>14}{b_t:>11.4f}")
    print("First 5 on the doctor's list:", [(x["id"], URG[x["urgency"]], x["arrival"] // 3600 * 100 + x["arrival"] % 3600 // 60) for x in b_out[:5]])
    print("Observation: selection sort makes the FEWEST swaps (at most n-1) but always ~n^2/2 comparisons, so it is slow. "
          "Quick sort makes more swaps (~n log n) but far fewer comparisons: O(n log n) average, O(n^2) worst "
          "(avoided here with a random pivot). Selection sort is unstable; quick sort is also unstable, "
          "which is safe here because (urgency, arrival) is unique.")

# ---------------------------------------------------------------- TASK 3
def task3():
    banner("TASK 3 - Double-booked slots (same patient, same slot)")
    P, S, n, inj = 20_000, 400, 20_000, 100
    codes = random.sample(range(P * S), n)                                  # unique (patient, slot) pairs
    bookings = [(c // S + 1, c % S) for c in codes]
    bookings += [random.choice(bookings[:n]) for _ in range(inj)]
    random.shuffle(bookings)

    def with_set(bk):
        seen, dups = set(), []
        for b in bk:
            if b in seen: dups.append(b)
            else: seen.add(b)
        return dups
    def with_list(bk):
        seen, dups = [], []
        for b in bk:
            if b in seen: dups.append(b)                                    # O(n) scan every time
            else: seen.append(b)
        return dups
    d1, t1 = timeit(with_set, bookings)
    d2, t2 = timeit(with_list, bookings)
    print(f"Bookings: {len(bookings):,} (including {inj} deliberate double-bookings)")
    print(f"  Hash set  : {len(d1)} flagged in {t1:.4f}s")
    print(f"  List scan : {len(d2)} flagged in {t2:.4f}s  (~{t2/t1:,.0f}x slower)")
    print(f"  Both methods agree: {sorted(d1) == sorted(d2)}")
    print("Most suitable structure: a hash set of (patientId, slot) pairs - an O(1) average membership test and insert, "
          "so the whole day is O(n) time and O(n) space, and a booking can be rejected the moment it is requested.\n"
          f"A list scan is O(n) per booking, i.e. O(n^2) overall: about {len(bookings)*(len(bookings)-1)//2:,} comparisons "
          "here, growing four-fold when volume doubles. It is unacceptable at hospital volumes.")

# ---------------------------------------------------------------- TASK 4
class Queue:
    """Walk-in token line: circular array, doubles when full."""
    def __init__(self, cap=4): self.buf = [None] * cap; self.head = 0; self.n = 0
    def enqueue(self, v):
        if self.n == len(self.buf):
            nb = [None] * (2 * len(self.buf))
            for i in range(self.n): nb[i] = self.buf[(self.head + i) % len(self.buf)]
            self.buf, self.head = nb, 0
        self.buf[(self.head + self.n) % len(self.buf)] = v; self.n += 1
    def dequeue(self):
        if self.n == 0: raise IndexError("no patients waiting")
        v = self.buf[self.head]; self.buf[self.head] = None
        self.head = (self.head + 1) % len(self.buf); self.n -= 1; return v
    def peek(self):
        if self.n == 0: raise IndexError("no patients waiting")
        return self.buf[self.head]
    def is_empty(self): return self.n == 0
    def __len__(self): return self.n

class Stack:
    """Recent-patients history: linked nodes."""
    class _N:
        __slots__ = ("v", "nxt")
        def __init__(s, v, n): s.v, s.nxt = v, n
    def __init__(self): self.top = None; self.n = 0
    def push(self, v): self.top = Stack._N(v, self.top); self.n += 1
    def pop(self):
        if self.top is None: raise IndexError("history is empty")
        v = self.top.v; self.top = self.top.nxt; self.n -= 1; return v
    def peek(self):
        if self.top is None: raise IndexError("history is empty")
        return self.top.v
    def is_empty(self): return self.top is None
    def __len__(self): return self.n
    def recent(self, k):
        out, cur = [], self.top
        while cur and len(out) < k: out.append(cur.v); cur = cur.nxt
        return out

def task4():
    banner("TASK 4 - Walk-in token Queue and 'recent patients viewed' Stack")
    q, token = Queue(), itertools.count(101)
    for name in ["Asha", "Ravi", "Meena", "Karthik", "Divya", "Suresh"]:
        t = next(token); q.enqueue((t, name)); print(f"  Token {t} issued to {name}")
    print(f"  Waiting: {len(q)} (buffer grew to {len(q.buf)}) | next: {q.peek()}")
    for _ in range(3): print("  Now calling:", q.dequeue())
    t = next(token); q.enqueue((t, "Latha")); print(f"  Token {t} issued to Latha (wrap-around reuse of buffer)")
    while not q.is_empty(): print("  Now calling:", q.dequeue())
    try: q.dequeue()
    except IndexError as e: print("  Edge case ->", e)

    h = Stack()
    print("\nDoctor opens patient files (stack, most recent on top):")
    for p in ["PT-4411 Asha", "PT-2087 Ravi", "PT-9132 Meena", "PT-3301 Karthik"]:
        h.push(p); print(f"  viewed {p:<18} recent(3) = {h.recent(3)}")
    print("  Back button ->", h.pop(), "| now showing", h.peek())
    while not h.is_empty(): h.pop()
    try: h.pop()
    except IndexError as e: print("  Edge case ->", e)
    print("Queue = FIFO (fair token order). Stack = LIFO (latest viewed patient first). All operations O(1).")

# ---------------------------------------------------------------- TASK 5
def greedy(slots, rule):
    keyf = {"earliest_finish": lambda s: (s[1], s[0]), "shortest": lambda s: (s[1] - s[0], s[0]),
            "earliest_start": lambda s: (s[0], s[1])}[rule]
    chosen, last_end = [], -1
    for s in sorted(slots, key=keyf):
        if s[0] >= last_end: chosen.append(s); last_end = s[1]
    return chosen

def dp_schedule(slots, weight=None):
    """Weighted interval scheduling; weight=None counts appointments (each worth 1)."""
    s = sorted(slots, key=lambda x: (x[1], x[0])); ends = [x[1] for x in s]; n = len(s)
    w = (lambda x: 1) if weight is None else weight
    p = [bisect_right(ends, s[i][0], 0, i) for i in range(n)]               # compatible prefix length
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = max(dp[i - 1], dp[p[i - 1]] + w(s[i - 1]))
    chosen, i = [], n
    while i > 0:
        if dp[i] == dp[i - 1]: i -= 1
        else: chosen.append(s[i - 1]); i = p[i - 1]
    return dp[n], chosen[::-1]

def fmt(slots): return ", ".join(f"{hhmm(a)}-{hhmm(b)}" for a, b in slots)

def brute(slots, weight=None):
    w = (lambda x: 1) if weight is None else weight; best = 0
    for mask in range(1 << len(slots)):
        pick = sorted((slots[i] for i in range(len(slots)) if mask >> i & 1), key=lambda x: x[0])
        if all(pick[i][1] <= pick[i + 1][0] for i in range(len(pick) - 1)):
            best = max(best, sum(w(x) for x in pick))
    return best

def task5():
    banner("TASK 5 - Dynamic programming: maximum appointments in a shift (greedy comparison)")
    shift = [(540, 600), (570, 660), (600, 645), (630, 720), (660, 690), (690, 780), (720, 750),
             (735, 840), (780, 810), (800, 900), (840, 870), (870, 960)]              # minutes from midnight
    print("Shift slots:", fmt(shift))
    cnt, chosen = dp_schedule(shift)
    print(f"\nDP optimum         : {cnt} appointments -> {fmt(chosen)}")
    for rule in ("earliest_finish", "shortest", "earliest_start"):
        g = greedy(shift, rule); print(f"Greedy {rule:<16}: {len(g)} appointments -> {fmt(g)}")

    print("\nCounter-example where greedy 'shortest first' fails:")
    tricky = [(0, 360), (300, 420), (360, 720)]
    g, (c, d) = greedy(tricky, "shortest"), dp_schedule(tricky)
    print(f"  slots {fmt(tricky)}\n  greedy shortest-first -> {len(g)} ({fmt(g)}) | DP -> {c} ({fmt(d)})")
    print("Counter-example where 'earliest start' fails:")
    tricky2 = [(540, 1020), (560, 600), (610, 650), (660, 700)]
    g = greedy(tricky2, "earliest_start"); c, d = dp_schedule(tricky2)
    print(f"  slots {fmt(tricky2)}\n  greedy earliest-start -> {len(g)} | DP -> {c} ({fmt(d)})")

    dur = lambda x: x[1] - x[0]
    print("\nWeighted variant (maximise total consultation minutes, long procedures worth more):")
    wslots = [(540, 600), (540, 720), (660, 720), (720, 780)]
    gw = greedy(wslots, "earliest_finish"); wv, wc = dp_schedule(wslots, dur)
    print(f"  slots {fmt(wslots)}\n  greedy earliest-finish -> {len(gw)} appts, {sum(map(dur, gw))} min | DP -> {len(wc)} appts, {wv} min ({fmt(wc)})")

    random.seed(99); ok = True
    for _ in range(200):
        n = random.randint(1, 11)
        sl = []
        for _ in range(n):
            a = random.randint(0, 40); sl.append((a, a + random.randint(1, 12)))
        ok &= dp_schedule(sl)[0] == brute(sl) == len(greedy(sl, "earliest_finish"))
        ok &= dp_schedule(sl, dur)[0] == brute(sl, dur)
    print(f"\nTest data: DP matches exhaustive search on 200 random cases: {ok}")
    print("Complexity: DP O(n log n) (sort + binary search) time, O(n) space; greedy earliest-finish O(n log n) time, "
          "O(1) extra space. For pure appointment COUNT, earliest-finish greedy is provably optimal and equals DP. "
          "Greedy shortest-first / earliest-start can fail; once slots carry different values (minutes, fees) greedy "
          "fails and DP is required.")

if __name__ == "__main__":
    task1(); task2(); task3(); task4(); task5()
