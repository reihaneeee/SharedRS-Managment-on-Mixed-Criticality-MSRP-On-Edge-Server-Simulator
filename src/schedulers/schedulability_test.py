import copy
from src.models.task import TaskSet
from src.schedulers.heft import simulate_heft_msrp_with_overflow

def simulate_preemptive_heft_return_ratio(task_set: TaskSet, alpha: float, m: int):
    task_set_copy = copy.deepcopy(task_set)

    # اعمال آلفا بر روی وظایف LO
    for task in task_set_copy.tasks:
        if task.criticality == 'LO':
            for node in task.nodes:
                # ذخیره‌ی مقدار اصلی C_LO (قبل از تغییر)
                orig_CLO = node.C_LO
                # مقیاس‌دهی صحیح: C_LO جدید = α × C_LO اصلی
                node.C_LO = alpha * orig_CLO

                # مقیاس‌دهی duration_normal برای همهٔ تکه‌ها (عادی و بحرانی)
                for ch in node.sequence_normal:
                    ch['duration_normal'] *= alpha

                # (نیازی به تغییر duration_overflow نیست)

            # مقیاس‌دهی هزینه‌های ارتباطی
            for key in task.communication_costs_normal:
                task.communication_costs_normal[key] *= alpha

    try:
        is_sched, qos, finish_times = simulate_heft_msrp_with_overflow(task_set_copy, m=m)
    except Exception as e:
        print(f"⚠️ Exception in simulate_heft: {e}")
        is_sched, qos, finish_times = False, 0.0, {}

    # محاسبه نسبت موفقیت وظایف HI
    hi_tasks = [t for t in task_set_copy.tasks if t.criticality == 'HI']
    if not hi_tasks:
        return True, 1.0, qos

    success_count = sum(1 for t in hi_tasks if t.id in finish_times and finish_times[t.id] <= t.deadline)
    hi_success_ratio = success_count / len(hi_tasks)

    return hi_success_ratio == 1.0, hi_success_ratio, qos


def schedulability_test(task_set, alpha, m):
    is_all_sched, _, _ = simulate_preemptive_heft_return_ratio(task_set, alpha, m)
    return is_all_sched


def schedulability_test_with_ratio(task_set, alpha, m):
    _, ratio, _ = simulate_preemptive_heft_return_ratio(task_set, alpha, m)
    return ratio