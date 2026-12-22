"""Explicit provenance relations; connected is not synonymous with empirical dependence."""
def lineage_components(nodes,edges):
    nodes=tuple(nodes)
    if len(set(nodes))!=len(nodes) or any(not isinstance(n,str) or not n for n in nodes):raise ValueError("unique node IDs")
    adj={n:set() for n in nodes}
    for a,b in edges:
        if a not in adj or b not in adj or a==b:raise ValueError("invalid edge")
        adj[a].add(b);adj[b].add(a)
    out={}
    for n in sorted(nodes):
        if n in out:continue
        stack=[n];seen={n}
        while stack:
            for d in adj[stack.pop()]:
                if d not in seen:seen.add(d);stack.append(d)
        cluster=min(seen)
        out.update((d,cluster) for d in seen)
    return adj,out

def relation(a,b,nodes,edges):
    adj,components=lineage_components(nodes,edges)
    if a not in adj or b not in adj:raise ValueError("unknown root")
    if a==b:return "same_root"
    if b in adj[a]:return "direct"
    if components[a]==components[b]:return "transitive_only"
    return "no_known_path"
