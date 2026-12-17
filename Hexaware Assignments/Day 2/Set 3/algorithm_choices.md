# Day 2 – Set 3: Logistics Network and Delivery Windows – Algorithm Choices

## Graph used (Task 3): adjacency list, two-way routes, NAG = central depot
```
NAG : DEL, BOM, HYD, CCU        GAU : IXA
DEL : NAG, AMD, CCU             IXA : GAU
BOM : NAG, AMD, BLR
AMD : DEL, BOM
HYD : NAG, BLR, MAA
BLR : BOM, HYD, MAA
MAA : HYD, BLR, CCU
CCU : NAG, DEL, MAA
```
GAU and IXA form a north-east feeder pair that is not linked to the main network, so DFS from NAG reaches 8 of the 10 hubs.

| # | Problem | Algorithm / structure | Time | Space | Why this choice |
|---|---|---|---|---|---|
| 1 | Hub codes, height, effect of sorted input | Binary Search Tree | Insert/search O(h) | O(n) | Sorted input turns the tree into a chain: height 10 for 10 hubs instead of 4 (middle-first order) |
| 2 | Tracking look-up; same-hub double scans | Hash map by tracking number, plus a map keyed by (tracking, hub) | O(n) | O(n) | O(1) average access; a count above 1 for a (tracking, hub) pair is a double scan. Comparing every pair would be O(n²) |
| 3a | Fewest hops between two hubs | BFS | O(V+E) | O(V) | Explores hubs in order of hop distance, so the first arrival is the shortest route (DEL → CCU → MAA = 2 hops) |
| 3b | Hubs reachable from the depot | DFS | O(V+E) | O(V) | Follows each route as far as it goes, which suits "everything reachable" questions |
| 4 | Best 4-hour window by average | Sliding window | O(n) | O(1) | Add the new hour and drop the oldest; the best window is 14:00–18:00 with an average of 405 parcels per hour |
| 5 | Palindromic route of hub codes | Two pointers on hub-code tokens | O(n) | O(n) for the token list | Compares whole hub codes from both ends, ignoring case and separators. "DEL-MAA-LED" is a letter palindrome but not a hub palindrome, so it is rejected |
