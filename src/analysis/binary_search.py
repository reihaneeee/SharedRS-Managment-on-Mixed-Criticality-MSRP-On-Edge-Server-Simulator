# src/binary_search.py

from src.models.task import TaskSet
from src.schedulers.schedulability_test import schedulability_test, schedulability_test_with_ratio

def binary_search_alpha(task_set: TaskSet, m: int, precision: float = 0.001) -> float:
    """
    Binary search for the maximum alpha in [0, 1] that satisfies schedulability.
    
    STOP CONDITION: If the schedulability ratio of HI tasks drops below 55%,
    the search stops and returns the best alpha found so far.
    
    Parameters:
        task_set (TaskSet): The task set to analyze.
        m (int): Number of processing cores.
        precision (float): Desired precision of the result (default: 0.001).
    
    Returns:
        float: The maximum feasible alpha, or 0.0 if none is found.
    """
    low, high = 0.0, 1.0
    best_alpha = 0.0
    
    # ---- Step 1: Check if even alpha = 0 can achieve at least 55% schedulability ----
    initial_ratio = schedulability_test_with_ratio(task_set, 0.0, m)
    if initial_ratio < 0.55:
        # Even with alpha = 0, less than 55% of HI tasks are schedulable
        return 0.0
    
    # ---- Step 2: Binary search ----
    while high - low > precision:
        mid = (low + high) / 2.0
        
        # Get the schedulability ratio for this alpha
        success_ratio = schedulability_test_with_ratio(task_set, mid, m)
        
        if success_ratio >= 0.55:
            # Alpha is acceptable (at least 55% of HI tasks are schedulable)
            best_alpha = mid
            low = mid
        else:
            # Alpha is NOT acceptable (less than 55% of HI tasks are schedulable)
            high = mid
        
        # ---- Step 3: STOP CONDITION ----
        # If the current mid is less than 0.55 AND the success ratio is below 55%,
        # stop the search immediately.
        if mid < 0.55 and success_ratio < 0.55:
            break
    
    return best_alpha


def binary_search_alpha_with_ccr(task_set: TaskSet, m: int, ccr: float, precision: float = 0.001) -> float:
    """
    Binary search for alpha with CCR (Communication to Computation Ratio) support.
    Uses the same 55% stop condition.
    """
    from src.schedulers.schedulability_test import schedulability_test_with_ratio
    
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
        
        if mid < 0.55 and success_ratio < 0.55:
            break
    
    return best_alpha
