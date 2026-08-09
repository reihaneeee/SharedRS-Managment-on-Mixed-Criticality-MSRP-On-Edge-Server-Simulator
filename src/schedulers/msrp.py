class SharedResource:
    def __init__(self, resource_id):
        self.id = resource_id
        self.ceiling = 0
        self.locked_by = None
        self.wait_queue = []      # FIFO

class MSRPManager:
    def __init__(self, resource_ids):
        self.resources = {res_id: SharedResource(res_id) for res_id in resource_ids}
        self.active_node_locks = {}   # node_id -> set of locked resource_ids

    def calculate_ceilings(self, tasks):
        # Preemption level: HI tasks first (shorter deadline = higher priority), then LO tasks
        sorted_tasks = sorted(tasks, key=lambda t: (0 if t.criticality == 'HI' else 1, t.deadline))
        for idx, task in enumerate(sorted_tasks):
            task.preemption_level = len(sorted_tasks) - idx

        for res in self.resources.values():
            res.ceiling = 0

        for task in tasks:
            for node in task.nodes:
                for chunk in getattr(node, 'sequence_normal', []):
                    if chunk.get('type') == 'critical':
                        rid = chunk['resource_id']
                        if rid in self.resources:
                            self.resources[rid].ceiling = max(
                                self.resources[rid].ceiling,
                                task.preemption_level
                            )

    def get_system_ceiling(self):
        locked_resources = set()
        for held in self.active_node_locks.values():
            locked_resources.update(held)
        if not locked_resources:
            return 0
        return max(self.resources[rid].ceiling for rid in locked_resources if rid in self.resources)

    def request_resource(self, res_id, node_info):
        node_id = node_info['node'].id
        held = self.active_node_locks.get(node_id, set())
        if len(held) > 0 and res_id not in held:
            raise RuntimeError(f"Non-nested violation: node {node_id} holds {held}, tried {res_id}")

        resource = self.resources[res_id]
        if resource.locked_by is None:
            resource.locked_by = node_id
            if node_id not in self.active_node_locks:
                self.active_node_locks[node_id] = set()
            self.active_node_locks[node_id].add(res_id)
            return True

        if resource.locked_by != node_id:
            if not any(item[0]['node'].id == node_id for item in resource.wait_queue):
                resource.wait_queue.append((node_info, node_info.get('chunk_idx', 0)))
            return False
        return True

    def release_resource(self, res_id, node_info):
        node_id = node_info['node'].id
        resource = self.resources.get(res_id)
        if resource and resource.locked_by == node_id:
            resource.locked_by = None
            if node_id in self.active_node_locks:
                self.active_node_locks[node_id].discard(res_id)
                if not self.active_node_locks[node_id]:
                    del self.active_node_locks[node_id]

            if resource.wait_queue:
                next_node_info, next_chunk_idx = resource.wait_queue.pop(0)
                next_node_id = next_node_info['node'].id
                resource.locked_by = next_node_id
                if next_node_id not in self.active_node_locks:
                    self.active_node_locks[next_node_id] = set()
                self.active_node_locks[next_node_id].add(res_id)
                return next_node_info, next_chunk_idx
        return None