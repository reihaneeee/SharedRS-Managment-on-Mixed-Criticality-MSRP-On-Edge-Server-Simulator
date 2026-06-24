import random

def rand_fixed_sum(n, total):
    """
        RandFixedSum for dividing time between critical sections
    """
    if n<= 0:
        return []
    if n==1:
        return [total]
    cuts = [random.random() * total for _ in range(n - 1)]
    cuts.sort()
    cuts = [0] + cuts + [total]
    return [cuts[i+1] - cuts[i] for i in range(n)]

def split_node_by_resources(node, T):
    """
        Dividing the node execution time into normal and critical parts based on the requested resources.
        output: A list of dictionaries in the form {'type': 'normal', 'critical', 'resource_id':id, 'duration':time}
    """
    # Select CSP (which is the percentage of total execution time allocated to critical section) between 0.1 and 1
    CSP = random.uniform(0.1, 1.0)

    # Tptal node time for both normal and overflow conditions
    total_time_normal = node.C_LO
    total_time_overflow = node.C_HI
    # if criticality == 'HI':
    #    total_time_normal = node.C_LO
    #    total_time_overflow = node.C_HI
    # else:  # 'LO'
    #    total_time_normal = node.C_LO
    #    total_time_overflow = node.C_HI

    # List of nodes this node has access to 
    resource_list = list(node.resource_req.keys())
    # Total number of accesses this node has to all resources
    total_accesses = sum(node.resource_req.values())

    if total_accesses == 0:
        # if the node has no resources, the total time is normal
        node.sequence_normal = [
            {'type': 'normal', 'resource_id': None, 'duration_normal': total_time_normal, 'duration_overflow': total_time_overflow}
            ]
        node.sequence_overrun = [
            {'type': 'normal', 'resource_id': None, 'duration_normal': total_time_normal, 'duration_overflow': total_time_overflow}
            ]
        return

    # Total critical section time = CSP percentage of the total node time
    critical_time_normal = total_time_normal * CSP
    critical_time_overflow = total_time_overflow * CSP

    # Split critical time betwen different accesses with RandFixedSum
    critical_parts_normal = rand_fixed_sum(total_accesses, critical_time_normal)
    critical_parts_overflow = rand_fixed_sum(total_accesses, critical_time_overflow)

    # Remaining time for noraml section
    normal_time_normal = total_time_normal - critical_time_normal
    normal_time_overflow = total_time_overflow - critical_time_overflow

    # Building sequence
    # For simplicity, we assume: [normal, critical, normal, critical, ...] 
    seq_normal = []
    seq_overflow = []

    # Helper function to add a normal part
    def add_normal(seq, dur_n, dur_o):
        if dur_n > 0 or dur_o > 0:
            seq.append({'type': 'normal', 'resource_id': None, 
                        'duration_normal': dur_n, 'duration_overflow': dur_o})

    # Helper function to add a critical part
    def add_critical(seq, res_id, dur_n, dur_o):
        seq.append({'type': 'critical', 'resource_id': res_id,
                    'duration_normal': dur_n, 'duration_overflow': dur_o})

    # Distribut normal and critical parts alternatly
    # Since the number of accesses is known, we create a list of resources with iteration
    expanded_resources = []
    for res_id, count in node.resource_req.items():
        expanded_resources.extend([res_id] * count)

    # If the number of accesses is large, we can alternate
    # For simplicity, let's assume the sequence: normal, critical1, normal, critical2, ..., normal
    # That is, the number of normal parts = the number of critical parts + 1
    num_critical = len(expanded_resources)
    # Divide the normal time into (num_critical + 1) parts
    normal_parts_normal = [normal_time_normal / (num_critical + 1)] * (num_critical + 1)
    normal_parts_overflow = [normal_time_overflow / (num_critical + 1)] * (num_critical + 1)

    idx_normal = 0
    for i in range(num_critical):
        # normal part
        add_normal(seq_normal, normal_parts_normal[idx_normal], normal_parts_overflow[idx_normal])
        add_normal(seq_overflow, normal_parts_normal[idx_normal], normal_parts_overflow[idx_normal])
        idx_normal += 1
        # critical part
        res_id = expanded_resources[i]
        add_critical(seq_normal, res_id, critical_parts_normal[i], critical_parts_overflow[i])
        add_critical(seq_overflow, res_id, critical_parts_normal[i], critical_parts_overflow[i])

    # last normal part
    add_normal(seq_normal, normal_parts_normal[idx_normal], normal_parts_overflow[idx_normal])
    add_normal(seq_overflow, normal_parts_normal[idx_normal], normal_parts_overflow[idx_normal])

    # Store the sequence in the node
    node.sequence_normal = seq_normal
    node.sequence_overflow = seq_overflow
 