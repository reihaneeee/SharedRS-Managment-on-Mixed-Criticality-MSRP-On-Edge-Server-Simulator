# src/schedulers/heft.py

import heapq
from src.schedulers.msrp import MSRPManager

def compute_ranku_heft(task, use_hi=False):
    nodes = {n.id: n for n in task.nodes}
    sorted_ids = sorted(nodes.keys(), reverse=True)
    ranku = {}
    for v_id in sorted_ids:
        v = nodes[v_id]
        if use_hi:
            exec_time = v.C_HI
            comm = getattr(task, 'communication_costs_overflow', {})
        else:
            exec_time = v.C_LO
            comm = getattr(task, 'communication_costs_normal', {})

        if not v.successors:
            ranku[v_id] = exec_time
        else:
            max_rank = 0.0
            for succ_id in v.successors:
                c = comm.get((v_id, succ_id), 0.0)
                cand = c + ranku[succ_id]
                if cand > max_rank:
                    max_rank = cand
            ranku[v_id] = exec_time + max_rank
    return ranku


def simulate_heft_msrp_with_overflow(task_set, m):
    # ---- initialisation ----
    msrp = MSRPManager([r.id for r in task_set.resources])
    msrp.calculate_ceilings(task_set.tasks)

    system_mode = 'NORMAL'
    overflow_triggered = False

    all_info = {}
    for task in task_set.tasks:
        ranku = compute_ranku_heft(task, use_hi=False)
        for node in task.nodes:
            seq = [dict(ch) for ch in node.sequence_normal]
            all_info[node.id] = {
                'task': task,
                'node': node,
                'ranku': ranku[node.id],
                'criticality': task.criticality,
                'sequence': seq,
                'seq_idx': 0,
                'chunk_rem_time': 0.0,
                'state': 'READY',
                'core': -1,
                'waiting_resource': None,
                'finish_time': float('inf'),
                'overflow_expanded': False
            }
            # اگر sequence خالی است، گره را بلافاصله تمام‌شده در نظر بگیر
            if not seq:
                all_info[node.id]['state'] = 'FINISHED'
                all_info[node.id]['finish_time'] = 0.0

    # mark source / sink as finished (already done above if empty, but ensure)
    for task in task_set.tasks:
        all_info[task.source_id]['state'] = 'FINISHED'
        all_info[task.source_id]['finish_time'] = 0.0
        all_info[task.sink_id]['state'] = 'FINISHED'
        all_info[task.sink_id]['finish_time'] = 0.0

    cores = [None] * m
    event_queue = []   # (time, event_type, id, data)
    counter = 0
    current_time = 0.0
    max_time = 500000.0

    def schedule_ready_tasks(time_now):
        nonlocal counter
        # build ready list
        ready = []
        for nid, info in all_info.items():
            if info['state'] != 'READY':
                continue
            if not all(all_info[p]['state'] == 'FINISHED' for p in info['node'].predecessors):
                continue
            if info['waiting_resource'] is not None:
                continue
            # اطمینان از معتبر بودن seq_idx
            if info['seq_idx'] >= len(info['sequence']):
                info['state'] = 'FINISHED'
                info['finish_time'] = time_now
                continue
            ready.append(info)

        # sort: HI first, then higher ranku
        ready.sort(key=lambda x: (0 if x['criticality'] == 'HI' else 1, -x['ranku']))

        # assign to idle cores
        for cid in range(m):
            if cores[cid] is not None:
                continue
            if not ready:
                break
            for i, info in enumerate(ready):
                if info['task'].preemption_level > msrp.get_system_ceiling():
                    info['core'] = cid
                    info['state'] = 'RUNNING'
                    start_chunk(cid, info, time_now)
                    ready.pop(i)
                    break

        # preemption
        for info in ready:
            if info['task'].preemption_level > msrp.get_system_ceiling():
                for cid in range(m):
                    if cores[cid] is None:
                        continue
                    curr = all_info[cores[cid]['node_id']]
                    if curr['task'].preemption_level < info['task'].preemption_level:
                        # preempt current node
                        curr['state'] = 'READY'
                        curr['core'] = -1
                        # release any held resource (non-nested ensures max one)
                        if curr['waiting_resource'] is not None:
                            msrp.release_resource(curr['waiting_resource'], curr)
                        cores[cid] = None
                        # start new node
                        info['core'] = cid
                        info['state'] = 'RUNNING'
                        start_chunk(cid, info, time_now)
                        ready.remove(info)
                        break
                if info in ready:
                    break

    def start_chunk(cid, info, time_now):
        nonlocal counter
        seq_idx = info['seq_idx']
        # اگر sequence خالی است یا seq_idx نامعتبر، گره تمام شود
        if not info['sequence'] or seq_idx >= len(info['sequence']):
            info['state'] = 'FINISHED'
            info['finish_time'] = time_now
            cores[cid] = None
            # overflow check (optional, but do it)
            if (system_mode == 'NORMAL' and not overflow_triggered
                and info['task'].is_overflow_candidate
                and info['criticality'] == 'HI'):
                overflow_triggered = True
            schedule_ready_tasks(time_now)
            return

        chunk = info['sequence'][seq_idx]
        if chunk['type'] == 'normal':
            dur = chunk['duration_normal'] if system_mode == 'NORMAL' else chunk['duration_overflow']
            info['chunk_rem_time'] = dur
            finish_time = time_now + dur
            cores[cid] = {'node_id': info['node'].id, 'finish_time': finish_time}
            heapq.heappush(event_queue, (finish_time, 'chunk_finish', counter, {'core': cid, 'node_id': info['node'].id}))
            counter += 1
        else:  # critical
            if msrp.request_resource(chunk['resource_id'], info):
                dur = chunk['duration_normal'] if system_mode == 'NORMAL' else chunk['duration_overflow']
                info['chunk_rem_time'] = dur
                finish_time = time_now + dur
                cores[cid] = {'node_id': info['node'].id, 'finish_time': finish_time}
                heapq.heappush(event_queue, (finish_time, 'chunk_finish', counter, {'core': cid, 'node_id': info['node'].id}))
                counter += 1
            else:
                info['state'] = 'BLOCKED'
                info['waiting_resource'] = chunk['resource_id']
                cores[cid] = None
                schedule_ready_tasks(time_now)

    # initial release (all tasks start at time 0, single instance)
    for task in task_set.tasks:
        for node in task.nodes:
            nid = node.id
            if nid in (task.source_id, task.sink_id):
                continue
            info = all_info[nid]
            # اگر sequence خالی است، FINISHED بماند
            if info['state'] == 'FINISHED':
                continue
            info['seq_idx'] = 0
            info['chunk_rem_time'] = 0.0
            info['state'] = 'READY'
            info['core'] = -1
            info['waiting_resource'] = None
            info['finish_time'] = float('inf')
            info['overflow_expanded'] = False
            info['sequence'] = [dict(ch) for ch in node.sequence_normal]
            if not info['sequence']:   # اگر بعد از کپی هم خالی بود، FINISHED کن
                info['state'] = 'FINISHED'
                info['finish_time'] = 0.0

    schedule_ready_tasks(0.0)

    # event loop
    while event_queue and current_time < max_time:
        event_time, event_type, _, event_data = heapq.heappop(event_queue)
        if event_time < current_time:
            continue
        current_time = event_time

        if event_type == 'chunk_finish':
            core = event_data['core']
            node_id = event_data['node_id']
            info = all_info[node_id]
            if info['state'] != 'RUNNING' or info['core'] != core:
                continue

            # محافظت در برابر seq_idx نامعتبر
            if info['seq_idx'] >= len(info['sequence']):
                info['state'] = 'FINISHED'
                info['finish_time'] = current_time
                cores[core] = None
                schedule_ready_tasks(current_time)
                continue

            chunk = info['sequence'][info['seq_idx']]
            if chunk['type'] == 'critical':
                unblocked = msrp.release_resource(chunk['resource_id'], info)
                if unblocked:
                    ub_info, _ = unblocked
                    ub_info['state'] = 'READY'
                    ub_info['waiting_resource'] = None

            info['seq_idx'] += 1
            if info['seq_idx'] >= len(info['sequence']):
                info['state'] = 'FINISHED'
                info['finish_time'] = current_time
                cores[core] = None
                # overflow trigger
                if (system_mode == 'NORMAL' and not overflow_triggered
                    and info['task'].is_overflow_candidate
                    and info['criticality'] == 'HI'):
                    overflow_triggered = True
                schedule_ready_tasks(current_time)
            else:
                start_chunk(core, info, current_time)

        # handle overflow mode switch
        if overflow_triggered and system_mode == 'NORMAL':
            system_mode = 'OVERFLOW'
            for info in all_info.values():
                task = info['task']
                if task.criticality == 'LO':
                    for ch in info['sequence']:
                        if ch['type'] == 'normal':
                            ch['duration_normal'] *= 0.5
                elif task.criticality == 'HI' and not info['overflow_expanded']:
                    # فقط اگر sequence اصلی وجود داشته باشد
                    if info['node'].sequence_overflow:
                        info['sequence'] = [dict(ch) for ch in info['node'].sequence_overflow]
                        info['overflow_expanded'] = True
            # recalc ranks
            for task in task_set.tasks:
                if task.criticality == 'HI':
                    new_ranku = compute_ranku_heft(task, use_hi=True)
                    for node in task.nodes:
                        all_info[node.id]['ranku'] = new_ranku[node.id]
            overflow_triggered = False
            schedule_ready_tasks(current_time)

        # termination check
        all_done = all(info['state'] == 'FINISHED' for info in all_info.values())
        if all_done:
            break

    # ---- compute task finish times ----
    task_finish_times = {}
    for task in task_set.tasks:
        max_f = 0.0
        for node in task.get_internal_nodes():
            f = all_info[node.id]['finish_time']
            if f > max_f:
                max_f = f
        task_finish_times[task.id] = max_f

    hi_tasks = [t for t in task_set.tasks if t.criticality == 'HI']
    lo_tasks = [t for t in task_set.tasks if t.criticality == 'LO']

    is_sched = all(task_finish_times[t.id] <= t.deadline for t in hi_tasks)

    qos = 0.0
    if lo_tasks:
        for t in lo_tasks:
            if task_finish_times[t.id] <= t.deadline:
                qos += 1.0
        qos /= len(lo_tasks)
    else:
        qos = 1.0

    return is_sched, qos, task_finish_times