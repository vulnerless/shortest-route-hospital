import math
import heapq
import time
import tracemalloc
import networkx as nx
import osmnx as ox

def haversine(a, b):
    r = 6371000
    lat1 = math.radians(a[1])
    lon1 = math.radians(a[0])
    lat2 = math.radians(b[1])
    lon2 = math.radians(b[0])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2*r*math.asin(math.sqrt(h))

def get_graph(city):
    g = ox.graph_from_place(city, network_type="drive")
    if hasattr(ox, "add_edge_lengths"):
        g = ox.add_edge_lengths(g)
    elif hasattr(ox, "distance") and hasattr(ox.distance, "add_edge_lengths"):
        g = ox.distance.add_edge_lengths(g)
    return g

def get_hospitals(g, city):
    tags = {"amenity": "hospital"}
    h = ox.features_from_place(city, tags)
    node_to_name = {}
    for _, row in h.iterrows():
        if "geometry" in row and row["geometry"] is not None:
            point = row["geometry"].centroid
            n = nearest_node_bruteforce(g, point.x, point.y)
            name = "Unknown Hospital"
            if "name" in row and row["name"]:
                name = str(row["name"])
            if n not in node_to_name or node_to_name[n] == "Unknown Hospital":
                node_to_name[n] = name
    return node_to_name


def nearest_node_bruteforce(g, x, y):
    best_node = None
    best_d2 = float("inf")
    for n, data in g.nodes(data=True):
        dx = data["x"] - x
        dy = data["y"] - y
        d2 = dx * dx + dy * dy
        if d2 < best_d2:
            best_d2 = d2
            best_node = n
    return best_node

def dijkstra(g, start, targets):
    dist = {start: 0.0}
    pq = [(0, start)]
    checked = 0
    while pq:
        d, u = heapq.heappop(pq)
        checked += 1
        if u in targets:
            return d, u, checked
        if d > dist.get(u, float("inf")):
            continue
        for v, data in g[u].items():
            w = data[0].get("length", 1)
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return None, None, checked

def astar(g, start, targets):
    def h(n):
        x1 = g.nodes[n]["x"]
        y1 = g.nodes[n]["y"]
        best = float("inf")
        for t in targets:
            x2 = g.nodes[t]["x"]
            y2 = g.nodes[t]["y"]
            d = haversine((x1,y1),(x2,y2))
            if d < best:
                best = d
        return best

    open_set = [(0, start)]
    gscore = {start: 0.0}
    checked = 0

    while open_set:
        _, u = heapq.heappop(open_set)
        checked += 1
        if u in targets:
            return gscore.get(u, float("inf")), u, checked
        for v, data in g[u].items():
            w = data[0].get("length", 1)
            ng = gscore.get(u, float("inf")) + w
            if ng < gscore.get(v, float("inf")):
                gscore[v] = ng
                f = ng + h(v)
                heapq.heappush(open_set, (f, v))
    return None, None, checked

def run_test(g, hospital_nodes, start):
    results = {}

    tracemalloc.start()
    t0 = time.time()
    d_dist, d_node, d_checked = dijkstra(g, start, hospital_nodes)
    t1 = time.time()
    mem1 = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    tracemalloc.start()
    t2 = time.time()
    a_dist, a_node, a_checked = astar(g, start, hospital_nodes)
    t3 = time.time()
    mem2 = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    d_val = None
    a_val = None
    if d_node is not None:
        d_val = nx.shortest_path_length(g, source=start, target=d_node, weight="length")
    if a_node is not None:
        a_val = nx.shortest_path_length(g, source=start, target=a_node, weight="length")

    results["dijkstra"] = {
        "distance": d_dist,
        "target": d_node,
        "validation": d_val,
        "checked": d_checked,
        "time": t1 - t0,
        "memory": mem1,
    }
    results["astar"] = {
        "distance": a_dist,
        "target": a_node,
        "validation": a_val,
        "checked": a_checked,
        "time": t3 - t2,
        "memory": mem2,
    }
    return results


def pretty_print_result(i, scenario_name, result, hospital_names):
    d = result["dijkstra"]
    a = result["astar"]

    d_name = hospital_names.get(d["target"], "Unknown Hospital")
    a_name = hospital_names.get(a["target"], "Unknown Hospital")
    d_dist_km = (float(d["distance"]) / 1000.0) if d["distance"] is not None else float("nan")
    a_dist_km = (float(a["distance"]) / 1000.0) if a["distance"] is not None else float("nan")
    d_val_km = (float(d["validation"]) / 1000.0) if d["validation"] is not None else float("nan")
    a_val_km = (float(a["validation"]) / 1000.0) if a["validation"] is not None else float("nan")

    print(f"\n--- Scenario {i}: {scenario_name} ---")
    print("- Dijkstra Algorithm")
    print(f"  Nearest Hospital: {d_name}")
    print(f"  Calculated Distance: {d_dist_km:.2f} km")
    print(f"  Validation Distance (NetworkX): {d_val_km:.2f} km")
    print(f"  Nodes Checked: {d['checked']} nodes")
    print(f"  Runtime: {d['time']:.4f} seconds")
    print(f"  Peak Memory Usage: {d['memory']/1024:.2f} KB")
    print("- A* Algorithm")
    print(f"  Nearest Hospital: {a_name}")
    print(f"  Calculated Distance: {a_dist_km:.2f} km")
    print(f"  Validation Distance (NetworkX): {a_val_km:.2f} km")
    print(f"  Nodes Checked: {a['checked']} nodes")
    print(f"  Runtime: {a['time']:.4f} seconds")
    print(f"  Peak Memory Usage: {a['memory']/1024:.2f} KB")

def random_nodes(g, k):
    nodes = list(g.nodes)
    import random
    return random.sample(nodes, k)

def main():
    city = "Potsdam, Germany"
    g = get_graph(city)
    hospital_names = get_hospitals(g, city)
    hospital_nodes = set(hospital_names.keys())

    scenarios = [
        ("Hauptbahnhof", (13.106, 52.392)),
        ("Brandenburg Gate", (13.045, 52.400)),
        ("Sanssouci Park", (13.040, 52.404)),
        ("Babelsberg", (13.094, 52.401)),
        ("University", (13.013, 52.413)),
    ]

    print(f"City: {city}")
    print(f"Graph: {g.number_of_nodes()} nodes, {g.number_of_edges()} edges")
    print(f"Hospital nodes: {len(hospital_nodes)}")

    for i, (name, (lon, lat)) in enumerate(scenarios, start=1):
        start_node = nearest_node_bruteforce(g, lon, lat)
        res = run_test(g, hospital_nodes, start_node)
        pretty_print_result(i, name, res, hospital_names)

if __name__ == "__main__":
    main()