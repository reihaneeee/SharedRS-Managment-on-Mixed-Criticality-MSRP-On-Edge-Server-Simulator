import copy
from src.generators.task_set_builder import TaskSetGenerator
from src.schedulers.heft import simulate_heft_msrp_with_overflow

task_set = TaskSetGenerator.generate(
    num_tasks=3, num_local_cores=2, num_servers=1,
    hi_ratio_param=0.5, num_resources_param=2, req_per_res_param=10,
    csp_param=0.5, server_capacity=4
)

print("Generated tasks:")
for t in task_set.tasks:
    print(f"  Task {t.id} ({t.criticality}): period={t.period}, deadline={t.deadline}, "
          f"nodes={len(t.get_internal_nodes())}, overflow_candidate={t.is_overflow_candidate}")

# بررسی sequence گره‌های داخلی
print("\nChecking node sequences:")
empty_seq_nodes = []
for t in task_set.tasks:
    for node in t.get_internal_nodes():
        if not node.sequence_normal:
            empty_seq_nodes.append((t.id, node.id))
            print(f"  WARNING: Task {t.id} Node {node.id} has empty sequence_normal! C_LO={node.C_LO}, C_HI={node.C_HI}")
if not empty_seq_nodes:
    print("  All internal nodes have non-empty sequences.")

alpha = 0.5
task_set_copy = copy.deepcopy(task_set)
for task in task_set_copy.tasks:
    if task.criticality == 'LO':
        for node in task.nodes:
            node.C_LO = alpha * node.C_HI
            for ch in node.sequence_normal:
                ch['duration_normal'] *= alpha
        for key in task.communication_costs_normal:
            task.communication_costs_normal[key] *= alpha

print(f"\nRunning simulation with alpha={alpha} ...")
try:
    is_sched, qos, finish_times = simulate_heft_msrp_with_overflow(task_set_copy, m=task_set.num_local_cores)
    print(f"Schedulable (all HI meet deadline): {is_sched}")
    print(f"QoS: {qos:.2%}")
    print("Task finish times:")
    for t in task_set_copy.tasks:
        ft = finish_times.get(t.id, float('inf'))
        dl = t.deadline
        print(f"  Task {t.id} ({t.criticality}): finish={ft:.2f}, deadline={dl:.2f}, met={ft <= dl}")
except Exception as e:
    print(f"Simulation failed with error: {e}")
    raise