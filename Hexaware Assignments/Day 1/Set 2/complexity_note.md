# Day 1 – Set 2: Retail Banking Transaction Review – Complexity Note

| Task | Technique / structure | Best | Average | Worst | Space | Justification |
|---|---|---|---|---|---|---|
| 1 | Binary search (100,000 sorted IDs) | 1 comparison | 15.69 (measured) | 17 | O(1) | Halves the range each step: O(log n). Needs sorted data |
| 1 | Linear search | 1 | ≈ n/2 = 50,000 | 100,000 | O(1) | No preparation needed, but 1,000 look-ups were ~880× slower than binary |
| 2 | Insertion sort (stable) | O(n) | O(n²) | O(n²) | O(1) | Fine for small or nearly sorted statements; 4,000 postings took 0.39 s |
| 2 | Merge sort (stable) | O(n log n) | O(n log n) | O(n log n) | O(n) | Guaranteed speed, stable; 0.007 s on 4,000 postings |
| 3 | Hash map keyed by (account, amount, merchant) holding the last timestamp | O(n) | O(n) | O(n) per pass* | O(n) | Each posting is checked in O(1); a nested-loop scan is O(n²). *Add O(n log n) if the file must be sorted by time first |
| 4 | Queue (circular array) – manual-review backlog | O(1) | O(1) | O(n) on a resize | O(n) | FIFO: oldest case is reviewed first |
| 4 | Stack (linked list) – reverse last adjustment | O(1) | O(1) | O(1) | O(n) | LIFO: only the most recent adjustment can be undone |
| 5 | Divide and conquer min/max | O(n) | O(n) | O(n) | O(log n) | ~1.66 n comparisons here (3n/2 − 2 for power-of-two n) |
| 5 | Brute-force scan | O(n) | O(n) | O(n) | O(1) | 2(n−1) = 199,998 comparisons; simpler and faster in Python |

## Stability (Task 2)
A sort is stable if records with equal keys keep their original order. Three transactions share the timestamp 10:15:00 (deposit, cheque, fee). Insertion and merge sort keep that order, so the running balance never goes below zero. The unstable selection sort moved the deposit behind the cheque and fee, which shows a false overdraft of −1,500. When timestamps tie, use a stable sort.

## Key decisions
- Binary search for ID look-ups on a sorted ledger; sort once, search many times.
- Merge sort (stable, O(n log n)) for statements; insertion sort only for tiny or almost sorted input.
- Hash map for duplicate detection: 100,200 transactions were scanned in 0.13 s and all 200 injected duplicates were flagged, matching a brute-force check on a subset.
- Queue and stack were written from scratch without library collections, as required.
