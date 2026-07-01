# src/critical_path.py

from src.data_structures import Task

def critical_path_length(task: Task, use_hi: bool = False, alpha: float = None) -> float:
    """
    Calculate the length of the longest path (critical path) in a DAG task.

    This function is flexible:
    - If alpha is None: uses raw C_LO (if use_hi=False) or raw C_HI (if use_hi=True).
    - If alpha is provided (only meaningful when use_hi=False):
        For LO tasks, uses alpha * C_HI as the weight.
        For HI tasks, still uses C_LO (which equals C_HI in the generated data).

    Parameters:
        task (Task): The task (DAG) to analyze.
        use_hi (bool): If True, use C_HI (overflow mode). If False, use C_LO (normal mode).
        alpha (float, optional): Scaling factor for LO tasks. If None, no scaling is applied.

    Returns:
        float: Length of the critical path (sum of node execution times along the longest chain).
    """
    nodes_dict = {n.id: n for n in task.nodes}
    source_id = task.source_id
    sink_id = task.sink_id

    # Topological order: since edges only go from lower id to higher id, sorting by id is valid.
    sorted_ids = sorted(nodes_dict.keys())
    dist = {nid: -float('inf') for nid in nodes_dict}
    dist[source_id] = 0.0

    for v_id in sorted_ids:
        if dist[v_id] == -float('inf'):
            continue
        v = nodes_dict[v_id]

        # ---- Determine weight of the current node ----
        if use_hi:
            # In HI mode, always use C_HI (regardless of criticality or alpha)
            weight = v.C_HI
        else:
            # In LO mode:
            # - For HI tasks: they use C_LO (which is typically equal to C_HI in our generation)
            # - For LO tasks: if alpha is provided, use alpha * C_HI; otherwise use C_LO
            if alpha is not None and task.criticality == 'LO':
                weight = alpha * v.C_HI
            else:
                weight = v.C_LO

        # Propagate the accumulated distance to successors
        for u_id in v.successors:
            new_dist = dist[v_id] + weight
            if new_dist > dist[u_id]:
                dist[u_id] = new_dist

    return dist[sink_id]  # sink node has zero weight, so this is the total path length
