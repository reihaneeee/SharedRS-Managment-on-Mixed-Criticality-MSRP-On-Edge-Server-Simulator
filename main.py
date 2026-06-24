# main.py

from src.task_set_builder import TaskSetGenerator

def print_node_details(node):
    print(f"   Node {node.id}:")
    print(f"      C_LO (Normal): {node.C_LO:.2f}")
    print(f"      C_HI (Overflow): {node.C_HI:.2f}")
    print(f"      Resource Requests: {node.resource_req}")

    if hasattr(node, 'sequence_normal'):
        print("      Normal Mode Sequence:")
        for part in node.sequence_normal:
            typ = "Normal" if part['type'] == 'normal' else f"Critical (Res {part['resource_id']})"
            print(f"         - {typ}: N={part['duration_normal']:.2f} / O={part['duration_overflow']:.2f}")

if __name__ == "__main__":
    # Generates 3 tasks. hi_ratio is randomly chosen internally.
    task_set = TaskSetGenerator.generate(num_tasks=3)

    print("=" * 80)
    print(f"Total Tasks: {len(task_set.tasks)}")
    print(f"Local Cores (m): {task_set.num_local_cores}")
    print(f"Edge Servers: {task_set.servers}")
    print(f"Total Resources: {len(task_set.resources)}")
    print(f"Generated HI Ratio: {task_set.hi_ratio:.2f}")
    print(f"System Utilization (Unorm * m): {task_set.Unorm * task_set.num_local_cores:.3f}")
    print("=" * 80)

    for task in task_set.tasks:
        print(f"\nTask {task.id} (Criticality: {task.criticality})")
        internal_nodes = task.get_internal_nodes()
        print(f"   Internal Nodes: {len(internal_nodes)}")

        for node in internal_nodes[:2]:  # Show first 2 nodes for brevity
            print_node_details(node)
        if len(internal_nodes) > 2:
            print(f"   ... and {len(internal_nodes) - 2} more nodes.")