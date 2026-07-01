# src/schedulability_test.py

from src.data_structures import TaskSet
import heapq

def compute_ranku_simple(task, use_hi=False, alpha=None):
    """
    Compute upward rank (ranku) for all nodes in a task WITHOUT communication costs.
    Formula: rank(v) = c(v) + max_{succ} { rank(succ) }
    """
    nodes = {n.id: n for n in task.nodes}
    sorted_ids = sorted(nodes.keys(), reverse=True)
    ranku = {}
    
    for v_id in sorted_ids:
        v = nodes[v_id]
        
        # Get execution time of current node
        if use_hi:
            if task.criticality == 'HI':
                exec_time = v.C_HI
            else:
                if alpha is not None:
                    exec_time = alpha * v.C_HI
                else:
                    exec_time = v.C_HI
        else:
            if task.criticality == 'LO' and alpha is not None:
                exec_time = alpha * v.C_HI
            else:
                exec_time = v.C_LO
        
        if not v.successors:
            ranku[v_id] = exec_time
        else:
            max_rank = 0.0
            for succ_id in v.successors:
                candidate = exec_time + ranku[succ_id]
                if candidate > max_rank:
                    max_rank = candidate
            ranku[v_id] = max_rank
    
    return ranku

def simulate_preemptive_heft_return_ratio(task_set: TaskSet, alpha: float, m: int):
    # ---- Step 1: Store original C_LO values and modify them ----
    original_c_lo = {}
    for task in task_set.tasks:
        for node in task.nodes:
            if task.criticality == 'LO':
                original_c_lo[node.id] = node.C_LO
                node.C_LO = alpha * node.C_HI
    
    # ---- Step 2: Compute ranku for all nodes ----
    ranku_dict = {}
    all_nodes_info = []
    for task in task_set.tasks:
        ranku = compute_ranku_simple(task, use_hi=False, alpha=alpha)
        ranku_dict[task.id] = ranku
        
        for node in task.get_internal_nodes():
            all_nodes_info.append({
                'task_id': task.id,
                'node': node,
                'ranku': ranku[node.id],
                'exec_time': node.C_LO,
                'criticality': task.criticality,
                'deadline': task.deadline
            })
    
    # ---- Step 3: Event-driven simulation with preemption ----
    class Event:
        def __init__(self, time, event_type, node_info, core_id=None, start_time=None):
            self.time = time
            self.event_type = event_type
            self.node_info = node_info
            self.core_id = core_id
            self.start_time = start_time
        
        def __lt__(self, other):
            return self.time < other.time
    
    node_finish_times = {}
    task_finish_times = {task.id: 0.0 for task in task_set.tasks}
    pred_completion = {}
    for task in task_set.tasks:
        for node in task.nodes:
            pred_completion[node.id] = 0.0
    
    processed_nodes = set()
    for task in task_set.tasks:
        processed_nodes.add(task.source_id)
        processed_nodes.add(task.sink_id)
    
    cores = [None] * m
    ready_nodes = []
    
    def update_ready_nodes():
        nonlocal ready_nodes
        ready_nodes = []
        for node_info in all_nodes_info:
            node = node_info['node']
            if node.id in processed_nodes or node.id in node_finish_times:
                continue
            all_pred_done = True
            for pred_id in node.predecessors:
                if pred_id not in processed_nodes and pred_id not in node_finish_times:
                    all_pred_done = False
                    break
            if all_pred_done:
                ready_nodes.append(node_info)
        ready_nodes.sort(key=lambda x: (0 if x['criticality'] == 'HI' else 1, -x['ranku']))
    
    update_ready_nodes()
    event_queue = []
    
    for core_id in range(m):
        if ready_nodes:
            node_info = ready_nodes.pop(0)
            heapq.heappush(event_queue, Event(0.0, 'start', node_info, core_id, start_time=0.0))
    
    current_time = 0.0
    
    while len(processed_nodes) + len(node_finish_times) < len(pred_completion):
        if not event_queue:
            break
        
        event = heapq.heappop(event_queue)
        current_time = event.time
        
        if event.event_type == 'start':
            node_info = event.node_info
            core_id = event.core_id
            node = node_info['node']
            exec_time = node_info['exec_time']
            
            update_ready_nodes()
            if ready_nodes:
                highest = ready_nodes[0]
                if (highest['criticality'] == 'HI' and node_info['criticality'] == 'LO') or \
                   (highest['criticality'] == node_info['criticality'] and 
                    highest['ranku'] > node_info['ranku'] and
                    highest['node'].id != node.id):
                    ready_nodes.append(node_info)
                    ready_nodes.sort(key=lambda x: (0 if x['criticality'] == 'HI' else 1, -x['ranku']))
                    continue
            
            cores[core_id] = {
                'node_info': node_info,
                'remaining_time': exec_time,
                'start_time': current_time
            }
            finish_time = current_time + exec_time

            heapq.heappush(event_queue, Event(finish_time, 'finish', node_info, core_id, start_time=current_time))
        
        elif event.event_type == 'finish':
            core_id = event.core_id
            node = event.node_info['node']
            
            if cores[core_id] is None or \
               cores[core_id]['node_info']['node'].id != node.id or \
               cores[core_id]['start_time'] != event.start_time:
                continue
                
            node_info = event.node_info
            
            node_finish_times[node.id] = current_time
            processed_nodes.add(node.id)
            
            task_id = node_info['task_id']
            if current_time > task_finish_times[task_id]:
                task_finish_times[task_id] = current_time
            
            for succ_id in node.successors:
                if current_time > pred_completion.get(succ_id, 0):
                    pred_completion[succ_id] = current_time
            
            cores[core_id] = None
            update_ready_nodes()
            if ready_nodes:
                next_node = ready_nodes.pop(0)
                heapq.heappush(event_queue, Event(current_time, 'start', next_node, core_id, start_time=current_time))
        
        # Check for preemption
        update_ready_nodes()
        if ready_nodes:
            highest = ready_nodes[0]
            for core_id in range(m):
                if cores[core_id] is not None:
                    running_info = cores[core_id]['node_info']
                    running_node = running_info['node']
                    
                    should_preempt = False
                    if highest['criticality'] == 'HI' and running_info['criticality'] == 'LO':
                        should_preempt = True
                    elif highest['criticality'] == running_info['criticality'] and \
                         highest['ranku'] > running_info['ranku'] and \
                         highest['node'].id != running_node.id:
                        should_preempt = True
                    
                    if should_preempt:
                        time_run = current_time - cores[core_id]['start_time']
                        remaining = cores[core_id]['remaining_time'] - time_run
                        
                        running_info['exec_time'] = remaining
                        ready_nodes.append(running_info)
                        ready_nodes.sort(key=lambda x: (0 if x['criticality'] == 'HI' else 1, -x['ranku']))
                        
                        preempting_node = ready_nodes.pop(0)
                        heapq.heappush(event_queue, Event(current_time, 'start', preempting_node, core_id, start_time=current_time))
                        cores[core_id] = None
    
    # ---- Step 4: Restore original C_LO values ----
    for task in task_set.tasks:
        for node in task.nodes:
            if task.criticality == 'LO' and node.id in original_c_lo:
                node.C_LO = original_c_lo[node.id]
    
    # ---- Step 5: Calculate HI success ratio ----
    hi_tasks = [t for t in task_set.tasks if t.criticality == 'HI']
    if not hi_tasks:
        return True, 1.0
    
    hi_success = 0
    for task in hi_tasks:
        completion_time = task_finish_times.get(task.id, float('inf'))
        if completion_time <= task.deadline:
            hi_success += 1
            
    hi_success_ratio = hi_success / len(hi_tasks)
    is_all_schedulable = (hi_success_ratio == 1.0)
    
    return is_all_schedulable, hi_success_ratio
def schedulability_test(task_set: TaskSet, alpha: float, m: int) -> bool:
    """
    Return True only if ALL HI tasks meet their deadlines.
    """
    is_all_sched, _ = simulate_preemptive_heft_return_ratio(task_set, alpha, m)
    return is_all_sched


def schedulability_test_with_ratio(task_set: TaskSet, alpha: float, m: int) -> float:
    """
    Return the ratio of HI tasks that meet their deadlines (0.0 to 1.0).
    """
    _, ratio = simulate_preemptive_heft_return_ratio(task_set, alpha, m)
    return ratio
