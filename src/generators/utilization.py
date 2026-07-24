import random

def rand_fixed_sum(n, total):
    if n <= 0: return []
    if n == 1: return [total]
    cuts = sorted([random.random() * total for _ in range(n - 1)])
    cuts = [0] + cuts + [total]
    return [cuts[i+1] - cuts[i] for i in range(n)]

def uunifast(n, total_sum, min_util=0.001):
    if n <= 0: return []
    if n == 1: return [max(min_util, total_sum)]
    nums = []
    sum_rem = total_sum
    for i in range(n - 1):
        next_sum = sum_rem * (random.random() ** (1 / (n - i)))
        nums.append(sum_rem - next_sum)
        sum_rem = next_sum
    nums.append(sum_rem)
    
    for i in range(n):
        if nums[i] >= 1.0:
            nums[i] = 0.99
        elif nums[i] < min_util:
            nums[i] = min_util
            
    total = sum(nums)
    return [x * total_sum / total for x in nums]

def assign_utilizations_to_nodes(nodes, T, criticality, U_i):
    n = len(nodes)
    if n == 0: return
    
    utils = uunifast(n, U_i)

    for node, u in zip(nodes, utils):
        factor = random.uniform(0.1, 1.0)
        
        if criticality == 'HI':
            node.C_HI = u * T 
            node.C_LO = u * factor * T   
        else:   # 'LO'
            node.C_LO = u * T                
            node.C_HI = node.C_LO * 0.5       
            
        node.T = T
        node.D = T
        node.criticality = criticality