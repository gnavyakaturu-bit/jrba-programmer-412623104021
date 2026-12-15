"""Core algorithms for Vaigai Parcel Service (Task 1)."""
import heapq


# AI-assisted (Claude), checked by me
def binary_search(sorted_items, target):
    """Return the index of target in a sorted list, or -1 if absent."""
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# AI-assisted (Claude), checked by me
def merge_sort(items, key=None):
    """Return a NEW list sorted ascending by key(item); stable."""
    if key is None:
        key = lambda x: x
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # take from right only if strictly smaller -> equal keys keep order
        if key(right[j]) < key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def find_duplicates(ids):
    """Return ids that appear more than once, each once, sorted A-Z."""
    seen = set()
    dups = set()
    for x in ids:
        if x in seen:
            dups.add(x)
        else:
            seen.add(x)
    return sorted(dups)


def top_k_heaviest(parcels, k):
    """Return ids of the k heaviest parcels; ties -> smaller id first."""
    if k <= 0:
        return []
    best = heapq.nsmallest(k, parcels, key=lambda p: (-p[1], p[0]))
    return [pid for pid, _ in best]


def build_graph(rows):
    """Build {town: {neighbour: km}} from (a, b, km) rows; roads are two-way."""
    graph = {}
    for a, b, km in rows:
        graph.setdefault(a, {})[b] = km
        graph.setdefault(b, {})[a] = km
    return graph


# AI-assisted (Claude), checked by me
def shortest_route(graph, start, end):
    """Dijkstra with heapq: return (total_km, [towns]) or (None, [])."""
    for town in (start, end):
        if town not in graph:
            raise ValueError(f"Unknown town: {town}")
    if start == end:
        return (0, [start])
    dist = {start: 0}
    prev = {}
    heap = [(0, start)]
    while heap:
        d, town = heapq.heappop(heap)
        if d > dist.get(town, float("inf")):
            continue  # stale heap entry
        if town == end:
            break
        for nb, km in graph[town].items():
            nd = d + km
            if nd < dist.get(nb, float("inf")):
                dist[nb] = nd
                prev[nb] = town
                heapq.heappush(heap, (nd, nb))
    if end not in dist:
        return (None, [])
    path = [end]
    while path[-1] != start:
        path.append(prev[path[-1]])
    path.reverse()
    return (dist[end], path)
