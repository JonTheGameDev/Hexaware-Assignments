# Day 2 – Set 2: Insurance Claims Processing – Complexity per Solution

| # | Solution | Data structure / pattern | Time | Space | Test cases covered |
|---|---|---|---|---|---|
| 1 | Claim-ID look-up and sorted listing | Binary Search Tree; inorder traversal gives sorted IDs | Insert/search O(log n) balanced, O(n) skewed; traversals O(n) | O(n) | Empty tree, repeated ID ignored, missing ID |
| 2 | Duplicate / near-duplicate claims | Hash table with chaining, key = upper-cased, space-stripped policy number + incident date | O(n·L) average (L = key length) | O(n) | Empty input, no duplicates, case and spacing variants, same policy with a different date |
| 3 | Shortest stage path; loop detection | Directed graph (adjacency list); BFS for shortest path, DFS (grey/black colouring) for loops | O(V+E) each | O(V) | Unreachable stage, same start and end, empty graph, loop and no-loop versions |
| 4 | Longest run of days above 100 claims | Variable-size sliding window | O(n) | O(1) | Empty list, no day above 100, all days above, tie goes to the first run |
| 5 | Merge two regional lists | Two pointers | O(n+m) | O(n+m) | Both empty, one empty, duplicates across lists |

**Which traversal gives sorted order?** Inorder (left, node, right).

**Collision handling:** Claims whose keys land in the same bucket are kept in that bucket's chain, and the full normalised key is compared on look-up, so different claims that share a bucket are never treated as duplicates.
