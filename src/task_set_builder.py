import random
from .data_structures import Node, Task, TaskSet
from .dag_generator import generate_dag
from .utilization_assigner import rand_fixed_sum, assign_utilizations_to_nodes
from .resource_allocator import generate_resources_and_assign
from .server_generator import generate_server
from .resource_time_splitter import split_node_by_resources

class TaskSetGenerator:
    @staticmethod
    def generate(num_tasks, num_local_cores=None):
        """
            Generate a complete TaskSet:
            param -> num_tasks:total number of tasks
                    hi_ratio = ratio of high-criticality tasks [0.1, 0.9]
                    num_local_cores: number of local system cores {4, 8, 16, 32}
            return : A TaskSet object
        """
        # choosing the number of loacal cores
        if num_local_cores is None:
            m = random.choice([4, 8, 16, 32])
        else: 
            m = num_local_cores

        # Normilized Utilozation for system [0.1, 1.0]
        Unorm = random.uniform(0.1, 1.0)
        total_system_utilization = Unorm * m

        # generating edge servers
        servers = generate_server()

        # Distribute total utilization across tasks with RandFixedSum
        task_utilization = rand_fixed_sum(num_tasks, total_system_utilization)

        # Determining the criticality of tasks according to the ratio
        hi_ratio = random.uniform(0.1, 0.9)
        num_hi = int(num_tasks * hi_ratio)
        num_lo = num_tasks - num_hi
        criticalities = ['HI'] * num_hi + ['LO'] * num_lo
        random.shuffle(criticalities)

        tasks = []

        for task_id in range(num_tasks):
            crit = criticalities[task_id]
            U_i = task_utilization[task_id]

            # Generate DAG with number of internal nodes between 20 and 50 
            # warning: in Project13_general explanations the number of nodes mentioned as [20, 50]
            # but in the general projects file the threshould was [5, 20]
            num_nodes = random.randint(20, 50)
            edges, total_nodes = generate_dag(num_nodes, p=0.1)

            # Create a list of nodes (initially with default values)
            nodes = []
            for i in range(total_nodes):
                node = Node(i, criticality=crit)
                nodes.append(node)
            
            # Set predecessors and successors based on edges
            for (u, v) in edges:
                nodes[u].successors.append(v)
                nodes[v].predecessors.append(u)

            # Choosing a period from the set
            T = random.choice([2000, 4000, 6000])

            # Allocating Utilization to internal nodes (except source and sink)
            internal_nodes = [ n for n in nodes if n.id not in (0, total_nodes-1) ]
            assign_utilizations_to_nodes(internal_nodes, T, crit, U_i)

            for node in internal_nodes:
                split_node_by_resources(node, T)

            # source and sink have zero run time
            nodes[0].C_LO = nodes[0].C_HI = 0.0
            nodes[-1].C_LO = nodes[-1].C_HI = 0.0

            nodes[0].T = nodes[0].D = T
            nodes[-1].T = nodes[-1].D = T

            # Creating Task Object
            task = Task(task_id, nodes, T, T, crit, source_id=0, sink_id=total_nodes-1)
            tasks.append(task)
        
        # Resource generation and request allocation
        resources, total_requests_per_resource = generate_resources_and_assign(tasks)

        # Creating the FINAL TASK SET
        task_set = TaskSet(tasks=tasks, num_local_cores=m, servers=servers, resources=resources
                           , total_requests_per_resource=total_requests_per_resource
                           , Unorm=Unorm, hi_ratio=hi_ratio)


        return task_set

