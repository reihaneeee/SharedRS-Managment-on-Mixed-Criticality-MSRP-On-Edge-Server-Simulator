from src.models.task import TaskSet
from src.schedulers.schedulability_test import schedulability_test_with_ratio

def binary_search_alpha(task_set: TaskSet, m: int, precision: float = 0.001) -> float:
    low, high = 0.0, 1.0
    best_alpha = 0.0

    initial_ratio = schedulability_test_with_ratio(task_set, 0.0, m)
    if initial_ratio < 0.55:
        return 0.0

    while high - low > precision:
        mid = (low + high) / 2.0
        success_ratio = schedulability_test_with_ratio(task_set, mid, m)

        if success_ratio >= 0.55:
            best_alpha = mid
            low = mid
        else:
            high = mid

    return best_alpha