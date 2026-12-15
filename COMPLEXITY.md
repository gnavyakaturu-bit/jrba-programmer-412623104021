# Complexity of algorithms.py

n = number of items, V = towns, E = roads, k = how many parcels asked for.

| Function | Time | Space | Reason |
|---|---|---|---|
| binary_search | O(log n) | O(1) | Each loop halves the search range; only a few index variables are kept. |
| merge_sort | O(n log n) | O(n) | log n levels of splitting, each level merges n items; merge lists and slices need extra n space. |
| find_duplicates | O(n) for the scan (plus O(d log d) to sort the d duplicate ids) | O(n) | One pass with set look-ups (O(1) each); the sets can hold n ids. |
| top_k_heaviest | O(n log k) | O(k) | heapq.nsmallest keeps a heap of only k items while scanning n parcels. |
| shortest_route | O((V + E) log V) | O(V) | Each road is relaxed once and each push/pop on the heap costs log V; dist, prev and heap hold about V towns. |
