# src/analysis/evaluator.py
import matplotlib.pyplot as plt
import numpy as np
from src.generators.task_set_builder import TaskSetGenerator
from src.analysis.binary_search import binary_search_alpha

class Evaluator:
    @staticmethod
    def plot_schedulability_vs_hi_ratio():
        hi_ratios = [0.1, 0.3, 0.5, 0.7, 0.9]
        schedulability_results = []
        qos_results = []

        for ratio in hi_ratios:
            sched_count = 0
            qos_sum = 0
            iterations = 10 # برای تست سریع روی 10 بگذارید، نهایی باید 100 باشد

            for _ in range(iterations):
                # باید TaskSetGenerator را طوری تغییر دهید که hi_ratio را به عنوان ورودی بگیرد
                # فعلا در کلاس شما رندوم است، باید آن را به پارامتر تبدیل کنید.
                task_set = TaskSetGenerator.generate(num_tasks=10, num_local_cores=4)
                task_set.hi_ratio = ratio
                best_alpha = binary_search_alpha(task_set, m=4)
                if best_alpha > 0:
                    sched_count += 1
                    qos_sum += best_alpha # کیفیت خدمات رابطه مستقیمی با آلفا دارد

            schedulability_results.append((sched_count / iterations) * 100)
            qos_results.append((qos_sum / iterations) * 100 if sched_count > 0 else 0)

        plt.figure(figsize=(10, 5))
        plt.subplot(1, 2, 1)
        plt.plot(hi_ratios, schedulability_results, marker='o', label='Schedulability (%)')
        plt.xlabel('HI / LO Ratio')
        plt.ylabel('Schedulability (%)')
        plt.title('Schedulability vs HI Ratio')
        plt.grid(True)

        plt.subplot(1, 2, 2)
        plt.plot(hi_ratios, qos_results, marker='s', color='orange', label='QoS (%)')
        plt.xlabel('HI / LO Ratio')
        plt.ylabel('QoS (Mean Alpha %)')
        plt.title('QoS vs HI Ratio')
        plt.grid(True)

        plt.tight_layout()
        plt.savefig('chart_hi_ratio.png')
        print("Chart saved as chart_hi_ratio.png")
