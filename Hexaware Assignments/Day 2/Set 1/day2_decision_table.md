# Day 2 – Set 1: Decision Table

| # | Problem | Data structure / pattern | Time | Space | Reason |
|---|---|---|---|---|---|
| 1 | Category browsing and search | Binary Search Tree | Insert/search O(log n) balanced, O(n) worst | O(n) | Inorder traversal returns categories sorted; sorted input degenerates the tree into a linked list (height n) |
| 2 | Instant SKU look-up | Hash table with chaining / built-in `dict` | Average O(1), worst O(n) | O(n) | Direct key access; chaining resolves collisions; `dict` was ~12× faster than the custom table on 100,000 look-ups |
| 3 | Deployment order, circular dependency | Directed graph, BFS (Kahn) / DFS topological sort | O(V+E) | O(V) | Dependencies are edges; a valid order exists only if the graph is acyclic; leftover nodes (BFS) or a back edge (DFS) reveal a cycle |
| 4 | Busiest 3-hour window | Sliding window | O(n) | O(1) | Add the entering hour, drop the leaving one; avoids re-summing (O(n·k)) |
| 5 | Pairs summing to a gift-card value | Two pointers on sorted list | O(n) | O(1) | Sorted order lets one pointer move inward from each end; brute force is O(n²) |
