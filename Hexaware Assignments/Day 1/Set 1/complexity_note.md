# Set 1 – Retail Order Desk: Complexity & Data-Structure Note

| Task | Technique / Structure | Time | Space | Why this choice |
|---|---|---|---|---|
| 1. Order look-up | Linear search | Best O(1), Avg/Worst O(n) | O(1) | Works on unsorted data; needs no preparation |
| 1. Order look-up | Binary search (on list sorted by orderId) | Best O(1), Avg/Worst O(log n) | O(1) | 50,000 records → max 16 comparisons vs ~25,000 average for linear; observed ≈250× faster on 1,000 look-ups. Sorting cost O(n log n) is paid once |
| 2. Rank by amount | Bubble sort (O(n²)) | Best O(n) with early exit, Avg/Worst O(n²) | O(1) | Simple baseline; 10,000 records took ≈2.6 s |
| 2. Rank by amount | Merge sort | O(n log n) all cases | O(n) | Guaranteed performance and stable; ≈0.014 s |
| 2. Rank by amount | Built-in `sorted` (Timsort) | Best O(n), Avg/Worst O(n log n) | O(n) | C-implemented, fastest (≈0.001 s) – use in production |
| 3. Duplicate orders | Hash map (`dict`) keyed by (customerId, amount, minute) | O(n) average | O(n) | O(1) average look-up per order; nested loops would be O(n²) ≈ 2.5 billion checks |
| 4. Undo edit | Stack (array/list, LIFO) | push/pop/peek O(1) | O(n) | The last edit must be reverted first → LIFO |
| 4. Dispatch line | Queue (linked list with head & tail, FIFO) | enqueue/dequeue O(1) | O(n) | Oldest order dispatched first → FIFO; `list.pop(0)` would be O(n) |
| 4. Built-in comparison | `list` as stack, `collections.deque` as queue | O(1) | O(n) | Faster than hand-written classes (C code, no Python-call overhead) |
| 5. Refund (greedy) | Largest denomination first | O(k log k) | O(1) | Optimal for INR notes/coins, but fails for e.g. {1,3,4} amount 6 (greedy 3 coins vs optimal 2) |
| 5. Refund (DP) | Bottom-up table `dp[a] = min(dp[a-d]) + 1` | O(amount × k) | O(amount) | Always optimal; use when the denomination set is arbitrary |

**Key take-aways**
- Binary search needs sorted data; for many repeated look-ups, sort once and search many times (or use a dict for O(1) ID look-up).
- O(n²) sorts are unusable at scale; use merge sort (stable, guaranteed) or the built-in sort.
- Hashing turns an O(n²) duplicate check into O(n) by trading memory for time.
- Greedy is fast but only correct when the problem has the greedy-choice property; DP is the safe fallback.
- Note: `orders.csv` contains 50,150 rows = 50,000 orders + 150 injected duplicates for Task 3.
