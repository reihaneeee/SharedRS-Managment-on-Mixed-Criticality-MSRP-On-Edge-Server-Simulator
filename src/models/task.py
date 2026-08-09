class Task:
    def __init__(self, id, nodes, period, deadline, criticality, source_id, sink_id):
        self.id = id
        self.nodes = nodes
        self.period = period
        self.deadline = deadline
        self.criticality = criticality
        self.source_id = source_id
        self.sink_id = sink_id
        
        self.preemption_level = None         
        self.is_overflow_candidate = False   
        
        self.ccr = 0.0                       
        self.communication_costs_normal = {}   
        self.communication_costs_overflow = {}      

    def get_internal_nodes(self):
        return [n for n in self.nodes if n.id not in (self.source_id, self.sink_id)]
    
class TaskSet:
    def __init__(self, tasks, num_local_cores, servers, resources, total_requests_per_resource, Unorm, hi_ratio):
        self.tasks = tasks
        self.num_local_cores = num_local_cores
        self.servers = servers
        self.resources = resources           
        self.total_requests_per_resource = total_requests_per_resource
        self.Unorm = Unorm
        self.hi_ratio = hi_ratio