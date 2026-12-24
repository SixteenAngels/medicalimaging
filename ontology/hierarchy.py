"""Build a reviewed disease hierarchy from stable ontology IDs."""
from collections import defaultdict

def build_hierarchy(records):
    nodes={}
    for row in records:
        key=row["class_id"]
        if key in nodes:
            raise ValueError("Duplicate concept "+key)
        nodes[key]=row
    parents={key:sorted(set(p for p in row.get("parents",[]) if p in nodes)) for key,row in nodes.items()}
    children=defaultdict(list)
    for key,values in parents.items():
        for parent in values:
            children[parent].append(key)
    pending={key:len(values) for key,values in parents.items()}
    queue=[key for key,count in pending.items() if count==0]
    visited=0
    while queue:
        key=queue.pop()
        visited+=1
        for child in children[key]:
            pending[child]-=1
            if pending[child]==0:
                queue.append(child)
    if visited!=len(nodes):
        raise ValueError("Cyclic disease hierarchy")
    return {key:{"parents":parents[key],"children":sorted(children[key]),
                 "unresolved_parents":sorted(set(nodes[key].get("parents",[]))-nodes.keys())}
            for key in sorted(nodes)}

def ancestors(hierarchy, key):
    seen=set()
    stack=list(hierarchy[key]["parents"])
    while stack:
        parent=stack.pop()
        if parent not in seen:
            seen.add(parent)
            stack.extend(hierarchy[parent]["parents"])
    return sorted(seen)
