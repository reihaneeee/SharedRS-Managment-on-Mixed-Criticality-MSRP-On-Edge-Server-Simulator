import random

def generate_dag(num_nodes, p=0.1):
    """ Genarate A DAG using Erdős–Rényi method
        internal nodes: 1 til num_nodes
        source = 0, sink = num_nodes + 1
        return: set of Edges (including source and sink)
        and toatal number of nodes
    """
    # Generating random edges only form i to j which i<j (preventing creating a cycle)
    edges = set()
    for i in range(1, num_nodes+1):
        for j in range (i+1, num_nodes+1):
            if random.random() < p:
                edges.add((i, j))

    # Detecting notdes without predecessor and successor
    has_predecessor = {i: False for i in range(1, num_nodes + 1)}
    has_successor = {i: False for i in range(1, num_nodes + 1)}
    for (u, v) in edges:
        has_predecessor[v] = True
        has_successor[u] = True

    # Connect source(0) to nodes without predecessor
    for i in range(1, num_nodes + 1):
        if not has_predecessor[i]:
            edges.add((0, i))

    # Connet sink(num_nodes+1) to node without successor
    for i in range(1, num_nodes + 1):
        if not has_successor[i]:
            edges.add((i, num_nodes + 1))

    total_nodes = num_nodes + 2
    return edges, total_nodes