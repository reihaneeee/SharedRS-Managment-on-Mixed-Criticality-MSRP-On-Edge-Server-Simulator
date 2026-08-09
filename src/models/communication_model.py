import random

class CommunicationModel:
    @staticmethod
    def generate_communication_costs(task, ccr: float):
        """
        Calculates the communication costs between dependent nodes in a task graph.
        As specified, this calculates costs for BOTH normal and overflow states based on the CCR.
        
        Args:
            task: The task object containing nodes and edges.
            ccr (float): The Communication to Computation Ratio.
            
        Returns:
            tuple: (comm_costs_normal, comm_costs_overflow)
        """
        # 1. Calculate total execution time (C_i) for BOTH operational states
        # Normal state (C_LO)
        total_c_normal = sum(node.C_LO for node in task.nodes)
        
        # Overflow state (C_HI)
        total_c_overflow = sum(node.C_HI for node in task.nodes)

        # 2. Calculate Average communication cost for BOTH states
        avg_comm_normal = ccr * total_c_normal
        avg_comm_overflow = ccr * total_c_overflow

        # Dictionaries to store costs: (source_node_id, dest_node_id) -> communication_cost
        comm_costs_normal = {}
        comm_costs_overflow = {}

        # 3. Calculate edge costs using Uniform distribution U(0.5 * Avg, 1.5 * Avg)
        for node in task.nodes:
            for succ_id in node.successors:
                # --- Normal State Cost ---
                min_norm = 0.5 * avg_comm_normal
                max_norm = 1.5 * avg_comm_normal
                comm_costs_normal[(node.id, succ_id)] = random.uniform(min_norm, max_norm)
                
                # --- Overflow State Cost ---
                min_over = 0.5 * avg_comm_overflow
                max_over = 1.5 * avg_comm_overflow
                comm_costs_overflow[(node.id, succ_id)] = random.uniform(min_over, max_over)

        # Attach both dictionaries to the task for the HEFT scheduler to use
        task.communication_costs_normal = comm_costs_normal
        task.communication_costs_overflow = comm_costs_overflow
        
        return comm_costs_normal, comm_costs_overflow