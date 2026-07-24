class Resource:
    def __init__(self, id):
        self.id = id
        self.ceiling = None         
        self.system_ceiling = None  
        self.wait_queue = []        
        self.is_locked = False
        self.locked_by = None        

    def __repr__(self):
        return f"Resource(id={self.id})"