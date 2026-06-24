class Node:
    def __init__(self, id, C_LO=0.0, C_HI=0.0, T=0, D=0, criticality='LO',
                 predecessors=None, successors=None, resource_req=None):
        self.id = id
        self.C_LO = C_LO
        self.C_HI = C_HI
        self.T = T
        self.D = D
        self.criticality = criticality      # 'HI' or 'LO'
        self.predecessors = predecessors if predecessors is not None else []
        self.successors = successors if successors is not None else []
        self.resource_req = resource_req if resource_req is not None else {}

    def __repr__(self):
        return f"Node(id = {self.id}, C_LO={self.C_LO:.2f}, C_HI={self.C_HI:.2f}, T={self.T})"
    
class Task:
    def __init__(self, id, nodes, period, deadline, criticality, source_id, sink_id):
        self.id = id
        self.nodes = nodes
        self.period = period
        self.deadline = deadline
        self.criticality = criticality
        self.source_id = source_id
        self.sink_id = sink_id

    def get_internal_nodes(self):
        """ all nodes except source and sink """
        return [n for n in self.nodes if n.id not in (self.source_id, self.sink_id)]
    
class TaskSet:
    def __init__(self, tasks, num_local_cores, servers, resources, total_requests_per_resource
                 , Unorm, hi_ratio):
        self.tasks = tasks
        self.num_local_cores = num_local_cores
        self.servers = servers
        self.resources = resources
        self.total_requests_per_resource = total_requests_per_resource
        self.Unorm = Unorm
        self.hi_ratio = hi_ratio