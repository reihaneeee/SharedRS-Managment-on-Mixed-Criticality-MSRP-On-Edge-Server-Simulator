# plot_results.py
import matplotlib.pyplot as plt
import numpy as np
import os
from src.task_set_builder import TaskSetGenerator
from src.schedulability_test import schedulability_test_with_ratio
from src.binary_search import binary_search_alpha

def run_simulation_plots():
    print("Starting simulation for plotting results (Please be patient)...")
    
    # Simulation configuration
    num_simulations = 100
    m = 4  # Number of processor cores
    
    # X-axis parameter: Varying number of tasks as specified in project requirements
    task_counts = [5, 10, 15, 20, 30, 40, 50]
    
    schedulability_results = []
    qos_results = []
    
    for count in task_counts:
        print(f"Simulating for task count: {count}...")
        sched_success_count = 0
        total_qos = 0.0
        
        for _ in range(num_simulations):
            # FIXED: Using the correct method name based on your main.py
            task_set = TaskSetGenerator.generate(num_tasks=count)
            
            # Find the best alpha value using binary search
            best_alpha = binary_search_alpha(task_set, m)
            
            if best_alpha > 0:
                # Task set is schedulable with the found alpha
                sched_success_count += 1
                total_qos += best_alpha
            else:
                # Check edge case where alpha is exactly 0.0
                ratio = schedulability_test_with_ratio(task_set, 0.0, m)
                if ratio >= 0.55:
                    sched_success_count += 1
                total_qos += 0.0
                
        # Calculate averages for the current task count configuration
        avg_sched = (sched_success_count / num_simulations) * 100
        avg_qos = (total_qos / num_simulations) * 100
        
        schedulability_results.append(avg_sched)
        qos_results.append(avg_qos)
        
    print("Simulation completed. Generating charts...")
    
    # Plotting Schedulability and QoS results
    plt.figure(figsize=(10, 6))
    plt.plot(task_counts, schedulability_results, marker='o', linestyle='-', color='#1f77b4', label='Schedulability (%)')
    plt.plot(task_counts, qos_results, marker='s', linestyle='--', color='#2ca02c', label='QoS for LO Tasks (%)')
    
    plt.xlabel('Number of Tasks', fontsize=12)
    plt.ylabel('Percentage (%)', fontsize=12)
    plt.title('System Performance: Schedulability & QoS vs. Number of Tasks', fontsize=14, fontweight='bold')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend(fontsize=11)
    
    # Save the generated figure to disk
    output_plot_path = 'simulation_results.png'
    plt.savefig(output_plot_path, dpi=300, bbox_inches='tight')
    print(f"Success! Plot saved as '{output_plot_path}'.")
    plt.show()

if __name__ == "__main__":
    run_simulation_plots()
