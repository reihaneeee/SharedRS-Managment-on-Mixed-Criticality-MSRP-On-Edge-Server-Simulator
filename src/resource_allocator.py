import random

def generate_resources_and_assign(tasks):
    """
        Generating shared resources (number 2 to 8) and allocate requests to internal nodes.
        return : list of resource IDs, dictionary of total requests per resource
    """
    num_resources = random.randint(2, 8)
    resource_ids = list(range(1, num_resources+1))

    all_internal_nodes = []
    for task in tasks:
        all_internal_nodes.extend(task.get_internal_nodes())

    total_request_per_resource = {}
    for res_id in resource_ids:
        total_req = random.choice([10, 30, 50, 80, 150])
        total_request_per_resource[res_id] = total_req
        for _ in range(total_req):
            if not all_internal_nodes:
                break
            choosen_node = random.choice(all_internal_nodes)
            if res_id not in choosen_node.resource_req:
                choosen_node.resource_req[res_id] = 0
            choosen_node.resource_req[res_id] += 1


    return resource_ids, total_request_per_resource