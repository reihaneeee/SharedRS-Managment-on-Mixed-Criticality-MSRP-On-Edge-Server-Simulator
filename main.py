# main.py

from src.task_set_builder import TaskSetGenerator
from src.schedulability_test import schedulability_test
from src.binary_search import binary_search_alpha
from src.critical_path import critical_path_length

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

def print_schedulability_analysis(task_set, alpha, m):
    """
    Print detailed schedulability analysis results.
    """
    print("\n" + "=" * 80)
    print("SCHEDULABILITY ANALYSIS (Preemptive HEFT Simulation)")
    print("=" * 80)

    print(f"Number of HI tasks: {sum(1 for t in task_set.tasks if t.criticality == 'HI')}")
    print(f"Number of LO tasks: {sum(1 for t in task_set.tasks if t.criticality == 'LO')}")
    print(f"Alpha used: {alpha:.4f}")
    print(f"Cores (m): {m}")

    # Check schedulability with given alpha
    is_schedulable = schedulability_test(task_set, alpha, m)
    print(f"\nSchedulable with alpha = {alpha:.4f}: {'✅ YES' if is_schedulable else '❌ NO'}")

    # Also check schedulability with alpha = 0 for comparison
    is_schedulable_zero = schedulability_test(task_set, 0.0, m)
    print(f"Schedulable with alpha = 0.0000: {'✅ YES' if is_schedulable_zero else '❌ NO'}")

    # Calculate and print critical path and total work for each HI task
    print("\n--- HI Tasks Details ---")
    for task in task_set.tasks:
        if task.criticality == 'HI':
            internal_nodes = task.get_internal_nodes()
            W = sum(n.C_HI for n in internal_nodes)
            L = critical_path_length(task, use_hi=True)
            print(f"\nTask {task.id}:")
            print(f"  Internal Nodes: {len(internal_nodes)}")
            print(f"  Total Work (W): {W:.2f}")
            print(f"  Critical Path (L): {L:.2f}")
            print(f"  Deadline: {task.deadline:.2f}")
            # Check if even the minimum possible time (critical path) exceeds deadline
            if L > task.deadline:
                print(f"ARNING: Critical Path ({L:.2f}) > Deadline ({task.deadline:.2f})")

    return is_schedulable

def run_simulation_for_alpha_search(num_tasks=10, precision=0.001):
    """
    Run the full simulation: generate tasks, search for best alpha, and display results.
    """
    print("\n" + "=" * 80)
    print(f"RUNNING BINARY SEARCH FOR BEST ALPHA (num_tasks={num_tasks})")
    print("=" * 80)

    # Generate a task set with more tasks for meaningful testing
    task_set = TaskSetGenerator.generate(num_tasks=num_tasks)
    m = task_set.num_local_cores

    print(f"Generated {len(task_set.tasks)} tasks")
    print(f"Local Cores (m): {m}")
    print(f"HI Ratio: {task_set.hi_ratio:.2f}")
    print(f"Unorm: {task_set.Unorm:.2f}")
    print(f"System Utilization (Unorm * m): {task_set.Unorm * m:.3f}")

    # Find best alpha using binary search
    print(f"\nSearching for best alpha with precision {precision}...")
    best_alpha = binary_search_alpha(task_set, m, precision)
    print(f"Best Alpha found: {best_alpha:.4f}")

    # Verify schedulability with best alpha
    print_schedulability_analysis(task_set, best_alpha, m)

    return task_set, best_alpha

if __name__ == "__main__":
    # ============================================================
    # PART 1: Original code (displaying task set details)
    # ============================================================
    print("=" * 80)
    print("PART 1: TASK SET GENERATION AND DETAILS")
    print("=" * 80)

    # Generates 3 tasks. hi_ratio is randomly chosen internally.
    task_set = TaskSetGenerator.generate(num_tasks=3)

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

    # ============================================================
    # PART 2: New code - Binary Search for Alpha
    # ============================================================
    print("\n" + "=" * 80)
    print("PART 2: BINARY SEARCH FOR OPTIMAL ALPHA")
    print("=" * 80)

    # Run the binary search with 10 tasks (you can change this number)
    # The 'precision' parameter controls how accurate the search is (default 0.001)
    # Lower precision = more accurate but slower
    try:
        task_set_full, best_alpha = run_simulation_for_alpha_search(
            num_tasks=10,    # Number of tasks to generate
            precision=0.001  # Search precision
        )

        # Additional: Show which tasks are HI and LO
        print("\n" + "=" * 80)
        print("TASK CRITICALITY SUMMARY")
        print("=" * 80)
        hi_tasks = [t for t in task_set_full.tasks if t.criticality == 'HI']
        lo_tasks = [t for t in task_set_full.tasks if t.criticality == 'LO']
        print(f"HI Tasks: {[t.id for t in hi_tasks]}")
        print(f"LO Tasks: {[t.id for t in lo_tasks]}")

        # Show deadlines of HI tasks
        print("\nHI Tasks Deadlines:")
        for task in hi_tasks:
            print(f"  Task {task.id}: deadline = {task.deadline:.2f}")

        # Show the found alpha and its meaning
        print("\n" + "=" * 80)
        print("FINAL RESULT")
        print("=" * 80)
        print(f"✅ Best Alpha = {best_alpha:.4f}")
        print(f"   This means LO tasks can execute for up to {best_alpha*100:.2f}% of their HI execution time")
        print(f"   while still keeping all HI tasks schedulable.")

    except Exception as e:
        print(f"\nrror during binary search simulation: {e}")
        print("   This might be due to missing functions or incorrect imports.")
        print("   Please check that all required files (schedulability_test.py, binary_search.py, critical_path.py) exist.")

    print("\n" + "=" * 80)
    print("END OF SIMULATION")
    print("=" * 80)
