"""Independent finite graph audit of lineage component coarsening; no scientific inference."""
import itertools,json
from lineage_graph_dev07 import lineage_components
def closure_reference(nodes,edges):
    # Independent Boolean matrix transitive closure, not the implementation's DFS.
    n=len(nodes);idx={v:i for i,v in enumerate(nodes)};a=[[i==j for j in range(n)] for i in range(n)]
    for s,t in edges:
        i,j=idx[s],idx[t];a[i][j]=a[j][i]=True
    for k in range(n):
        for i in range(n):
            for j in range(n):
                a[i][j]=a[i][j] or (a[i][k] and a[k][j])
    return {nodes[i]:min(nodes[j] for j in range(n) if a[i][j]) for i in range(n)}
def coarsens(fine,coarse):
    if set(fine)!=set(coarse):raise ValueError('same roster required')
    owners={}
    for k,v in fine.items():
        w=coarse[k]
        if v in owners and owners[v]!=w:return False
        owners[v]=w
    return True
def report():
    nodes=tuple('ABCDE');all_edges=list(itertools.combinations(nodes,2));components={}
    for mask in range(1<<len(all_edges)):
        e=[x for i,x in enumerate(all_edges) if mask>>i&1]
        _,actual=lineage_components(nodes,e);ref=closure_reference(nodes,e)
        if actual!=ref:raise AssertionError(('reference mismatch',mask))
        components[mask]=actual
    additions=merged=unchanged=0;counts={}
    for mask,fine in components.items():
        k=len(set(fine.values()));counts[k]=counts.get(k,0)+1
        for bit in range(len(all_edges)):
            if mask>>bit&1:continue
            coarse=components[mask|(1<<bit)];kc=len(set(coarse.values()))
            if not coarsens(fine,coarse) or kc not in (k,k-1):raise AssertionError(('not coarsening',mask,bit))
            a,b=all_edges[bit];expected=k-int(fine[a]!=fine[b])
            if kc!=expected:raise AssertionError(('wrong merge count',mask,bit))
            additions+=1;merged+=kc<k;unchanged+=kc==k
    return dict(schema='v36_dev180_graph_coarsening_reference_v1',scope='exhaustive five-node undirected graph diagnostic, not empirical independence',nodes=list(nodes),possible_edges=len(all_edges),graphs=len(components),one_edge_additions=additions,merging_additions=merged,nonmerging_additions=unchanged,component_count_histogram={str(k):v for k,v in sorted(counts.items())},independent_reference='Boolean matrix closure',actual_independence_proven=False,scientific_admission=False,source_dispatch=False,model_training=False,calibration_access=False,holdout_access=False)
if __name__=='__main__':print(json.dumps(report(),sort_keys=True,indent=2))
