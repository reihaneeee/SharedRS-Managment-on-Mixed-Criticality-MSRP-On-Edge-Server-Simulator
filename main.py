from src.generators.task_set_builder import TaskSetGenerator

def main():
    print("--- Starting TaskSet Generation ---")
    
    num_tasks = 10
    task_set = TaskSetGenerator.generate(num_tasks=num_tasks)
    
    print("\n[System Info]")
    print(f"Number of Local Cores (m): {task_set.num_local_cores}")
    print(f"Normalized Utilization (Unorm): {task_set.Unorm:.4f}")
    print(f"Edge Servers (Cores per server): {task_set.servers}")
    
    print("\n[Resource Info]")
    print(f"Total Shared Resources: {len(task_set.resources)}")
    for res_id, reqs in task_set.total_requests_per_resource.items():
        print(f"  - Resource {res_id}: {reqs} total requests across all tasks")
        
    print("\n[Tasks Info]")
    hi_count = sum(1 for t in task_set.tasks if t.criticality == 'HI')
    lo_count = len(task_set.tasks) - hi_count
    print(f"Total Tasks: {len(task_set.tasks)} (HI: {hi_count}, LO: {lo_count})")
    
    # چاپ اطلاعات یک وظیفه نمونه (وظیفه شماره 0)
    sample_task = task_set.tasks[0]
    internal_nodes = sample_task.get_internal_nodes()
    print(f"\n[Sample Task 0 Analysis]")
    print(f"Criticality: {sample_task.criticality}")
    print(f"Period/Deadline: {sample_task.period}")
    print(f"Total Internal Nodes: {len(internal_nodes)}")
    print(f"CCR (for HEFT): {sample_task.ccr}")
    print(f"Is Overflow Candidate: {sample_task.is_overflow_candidate}")
    
    # بررسی گره‌های دارای دسترسی به منابع در این وظیفه
    nodes_with_resources = [n for n in internal_nodes if n.resource_req]
    if nodes_with_resources:
        sample_node = nodes_with_resources[0]
        print(f"\n[Sample Node in Task 0 with Resource Access]")
        print(f"Node ID: {sample_node.id}")
        print(f"Resources Requested: {sample_node.resource_req}")
        print(f"C_LO: {sample_node.C_LO:.2f}, C_HI: {sample_node.C_HI:.2f}")
        print(f"Sequence (Normal execution chunks):")
        for seq in sample_node.sequence_normal:
             print(f"  -> {seq['type']} | Duration: {seq['duration_normal']:.2f} | Resource: {seq['resource_id']}")
    else:
        print("\n[No nodes in Task 0 request shared resources.]")

if __name__ == "__main__":
    main()