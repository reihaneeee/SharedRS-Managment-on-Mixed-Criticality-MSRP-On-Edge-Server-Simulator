# src/generators/task_set_builder.py

import random
from src.models.node import Node
from src.models.task import Task, TaskSet
from src.generators.dag_generator import generate_dag
from src.generators.utilization import rand_fixed_sum, assign_utilizations_to_nodes
from src.generators.system_generator import generate_server, generate_resources_and_assign
from src.generators.resource_time_splitter import split_node_by_resources
from src.models.communication_model import CommunicationModel

class TaskSetGenerator:
    @staticmethod
    def generate(num_tasks, num_local_cores=None, num_servers=None, hi_ratio_param=None,
                 num_resources_param=None, req_per_res_param=None,
                 csp_param=None, server_capacity=None):

        m = num_local_cores if num_local_cores is not None else random.choice([4, 8, 16, 32])
        s = num_servers if num_servers is not None else random.randint(1, 10)

        Unorm = random.uniform(0.1, 1.0)
        total_system_utilization = Unorm * m

        servers = generate_server(m_servers=s, server_capacity=server_capacity)
        task_utilization = rand_fixed_sum(num_tasks, total_system_utilization)

        hi_ratio = hi_ratio_param if hi_ratio_param is not None else random.uniform(0.1, 0.9)
        num_hi = int(num_tasks * hi_ratio)
        num_lo = num_tasks - num_hi
        criticalities = ['HI'] * num_hi + ['LO'] * num_lo
        random.shuffle(criticalities)

        tasks = []
        for task_id in range(num_tasks):
            crit = criticalities[task_id]
            U_i = task_utilization[task_id]
            num_nodes = random.randint(20, 50)
            edges, total_nodes = generate_dag(num_nodes, p=0.1)
            nodes = [Node(i, criticality=crit) for i in range(total_nodes)]
            for (u, v) in edges:
                nodes[u].successors.append(v)
                nodes[v].predecessors.append(u)
            T = random.choice([2000, 4000, 6000])
            internal_nodes = [n for n in nodes if n.id not in (0, total_nodes-1)]
            assign_utilizations_to_nodes(internal_nodes, T, crit, U_i)
            nodes[0].C_LO = nodes[0].C_HI = nodes[-1].C_LO = nodes[-1].C_HI = 0.0
            nodes[0].T = nodes[0].D = nodes[-1].T = nodes[-1].D = T
            task = Task(task_id, nodes, T, T, crit, source_id=0, sink_id=total_nodes-1)
            tasks.append(task)

        resources, total_requests_per_resource = generate_resources_and_assign(
            tasks, num_resources_param, req_per_res_param)

        for task in tasks:
            C_i = sum(n.C_LO for n in task.get_internal_nodes())
            ccr_value = random.choice([0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75])
            task.ccr = ccr_value
            CommunicationModel.generate_communication_costs(task, ccr_value)
            for node in task.get_internal_nodes():
                split_node_by_resources(node, task.period, csp_param)

        hi_tasks = [t for t in tasks if t.criticality == 'HI']
        num_candidates = max(1, int(len(hi_tasks) * 0.30)) if hi_tasks else 0
        candidates = random.sample(hi_tasks, min(num_candidates, len(hi_tasks))) if hi_tasks else []
        for cand in candidates:
            cand.is_overflow_candidate = True

        task_set = TaskSet(tasks=tasks, num_local_cores=m, servers=servers,
                           resources=resources,
                           total_requests_per_resource=total_requests_per_resource,
                           Unorm=Unorm, hi_ratio=hi_ratio)
        return task_set