import random

def generate_server():
    """
        Edge Server Production:
        number of servers : 1 to 10 and each server: 4 to 64 cores
    """

    num_servers = random.randint(1, 10)
    servers = [random.randint(4, 64) for _ in range(num_servers)]
    return servers