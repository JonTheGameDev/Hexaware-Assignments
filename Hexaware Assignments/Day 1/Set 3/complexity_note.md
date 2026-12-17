# Day 1 – Set 3: Hospital Appointment Desk – Complexity and Data-Structure Note

| Task | Technique / structure | Time (best / avg / worst) | Space | Observed result | Why chosen |
|---|---|---|---|---|---|
| 1 | Linear search | O(1) / O(n) / O(n) | O(1) | 0.40 s for 1,000 look-ups on 20,000 records | Works on unsorted data but scans ~10,000 records per look-up |
| 1 | Binary search | O(1) / O(log n) / O(log n) | O(1) | 0.0015 s (~257× faster), at most 15 steps | Roster is sorted by patient ID, so the range halves each step |
| 2 | Selection sort | O(n²) / O(n²) / O(n²) | O(1) | 4,990 swaps, 12,497,500 comparisons, 1.64 s (5,000 appointments) | Fewest swaps, but always scans the full unsorted part |
| 2 | Quick sort (random pivot) | O(n log n) / O(n log n) / O(n²) | O(log n) stack | 39,014 swaps, 73,387 comparisons, 0.014 s | Far fewer comparisons, so much faster overall |
| 3 | Hash set of (patientId, slot) | O(1) per booking average | O(n) | 100 double-bookings found in 0.0035 s | Membership test is O(1); can reject a booking on entry |
| 3 | List scan (rejected) | O(n) per booking, O(n²) total | O(n) | 3.2 s, ~924× slower, ≈202 million comparisons | Cost quadruples if volume doubles |
| 4 | Queue (circular array) – walk-in tokens | O(1) per operation | O(n) | Tokens called in issue order | FIFO fairness |
| 4 | Stack (linked nodes) – recently viewed | O(1) per operation | O(n) | Most recent patient on top, Back pops it | LIFO: latest viewed first |
| 5 | DP (weighted interval scheduling) | O(n log n) | O(n) | 7 appointments, matches exhaustive search on 200 random cases | Always optimal, also handles weighted slots |
| 5 | Greedy earliest-finish | O(n log n) | O(1) extra | 7 appointments (optimal for a count) | Fast and correct for counting appointments |
| 5 | Greedy shortest-first / earliest-start | O(n log n) | O(1) extra | 5 vs 7 on the shift data; 1 vs 2–3 on counter-examples | Not optimal; shown only for comparison |

## Selection sort vs quick sort
Selection sort swaps at most n − 1 times, which matters only when a swap is very costly. In every other respect quick sort wins: ~73,000 comparisons against 12.5 million on the same 5,000 appointments. The built-in sort (Timsort) was fastest at 0.002 s.

## Greedy vs DP (Task 5)
Choosing the slot that finishes earliest is provably optimal for maximising the number of appointments, so it matches the DP result. Shortest-first and earliest-start fail (for example slots 00:00–06:00, 05:00–07:00, 06:00–12:00: greedy gets 1, the optimum is 2). When slots have different values, such as consultation minutes, even earliest-finish fails (180 minutes against 240 for DP), so DP is the safe general solution.

## Paper trace
The typed selection-sort trace on six appointments (urgency, arrival) is printed at the start of Task 2 in `console_output.txt`.
