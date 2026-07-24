class Node:
    def __init__(self, id, C_LO=0.0, C_HI=0.0, T=0, D=0, criticality='LO'):
        self.id = id
        self.C_LO = C_LO
        self.C_HI = C_HI
        self.T = T
        self.D = D
        self.criticality = criticality      
        self.predecessors = []
        self.successors = []
        self.resource_req = {}             
        self.sequence_normal = []
        self.sequence_overflow = []

    def __repr__(self):
        return f"Node(id={self.id}, C_LO={self.C_LO:.2f}, C_HI={self.C_HI:.2f}, T={self.T})"