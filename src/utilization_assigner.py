import random

def rand_fixed_sum(n, total):
    """
        Generating n random numbers with exact sum total.
        (for distributing utiliztion between tasks (can be any number))
        if n=1, return the same sum
    """
    if n<=0:
        return []
    if n == 1:
        return [total]
    
    # Generatign n-1 random cut points between 0 and total
    cuts = [random.random() * total for _ in range(n - 1)]
    cuts.sort()     # Sorting to identify chunks

    # Add 0 and total to the beginning and end of the cut points
    cuts = [0] + cuts + [total]

    # Calculate the length of each piece
    result = [cuts[i+1] - cuts[i] for i in range(n)]
    return result


def uunifast(n, total_sum, min_util=0.001):
    """
        Implementing Uunifast algorithm for generating n random numbers with sum total_sum
        (for distributing utilization between nodes)
        Each number is between 0 and 1 
    """
    if n <= 0:
        return []
    if n==1:
        return [max(min_util, total_sum)]
    nums = []
    sum_rem = total_sum

    for i in range(n - 1):
        remaining = n - i
        next_sum = sum_rem * (random.random() ** (1 / remaining))
        u_i = sum_rem - next_sum
        nums.append(u_i)
        sum_rem = next_sum
    nums.append(sum_rem)

    # Apply minimom efficiency and renormilize
    for i in range(n):
        if nums[i] < min_util:
            nums[i] = min_util
    # Reaggregate and normalize to the original total
    total = sum(nums)
    if total > 0:
        nums = [x * total_sum / total for x in nums]

    return nums

def assign_utilizations_to_nodes(nodes, T, criticality, U_i):
    """
        Distributing U_i utiliztion (which is obtained form RandFixedSum) 
        among internal nodes and calculates C_LO and C_HI

        ** if U_i > 1, we limit it to 1 so that UUnifast produces numbers<1
        (because nodes can have utilization less than 1)
    """
    n = len(nodes)
    if n==0:
        return
    
    # Limit U_i to 1 to satisfy the node efficiency condition < 1
    effective_U = min(U_i , 1.0)

    # Total task efficiency between for each task is [0.1, 1.0]
    # this way the util of each node will be less than 1 (like in the pg-2 of document)
    utils = uunifast(n, effective_U)

    for node, u in zip(nodes, utils):

        # Caculating the running time of nodes 
        overflow_util = u
        # Incremental factor between 0.1 and 1.0 
        factor = random.uniform(0.1, 1.0)

        if criticality == 'HI':
            # overrn time = overrun utilization * period
            node.C_HI = overflow_util * T 
            # normal time = (overflow utilization * coefficient between 0.1 and 1) * period (pg-2)
            node.C_LO = (overflow_util * factor) * T   
       

        else:   #'LO'
            # based on pg-6 the overflow time is half of the normal time
            normal_util = u * factor
            #node.C_LO = node.C_HI * 0.5
            #node.C_HI = normal_util * T

            # I am not really sure about this - we should check this with TA
            node.C_LO = normal_util * T
            node.C_HI = node.C_LO * 0.5
            

        node.T = T
        node.D = T
        node.criticality = criticality