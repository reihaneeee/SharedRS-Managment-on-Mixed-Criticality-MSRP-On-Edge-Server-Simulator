import random
from src.models.resource import Resource

def generate_server(m_servers=None, server_capacity=None):
    num_servers = m_servers if m_servers is not None else random.randint(1, 10)
    return [server_capacity if server_capacity is not None else random.randint(4, 64) for _ in range(num_servers)]

def generate_resources_and_assign(tasks, num_resources_param=None, req_per_res_param=None):
    num_resources = num_resources_param if num_resources_param is not None else random.randint(2, 8)
    resources = [Resource(res_id) for res_id in range(1, num_resources + 1)]

    all_internal_nodes = []
    for task in tasks:
        all_internal_nodes.extend(task.get_internal_nodes())

    total_request_per_resource = {}
    for res in resources:
        total_req = req_per_res_param if req_per_res_param is not None else random.choice([10, 30, 50, 80, 150])
        total_request_per_resource[res.id] = total_req
        for _ in range(total_req):
            if not all_internal_nodes:
                break
            choosen_node = random.choice(all_internal_nodes)
            choosen_node.resource_req[res.id] = choosen_node.resource_req.get(res.id, 0) + 1

    return resources, total_request_per_resource