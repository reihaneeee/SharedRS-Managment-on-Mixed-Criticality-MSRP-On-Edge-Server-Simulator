import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm
from src.generators.task_set_builder import TaskSetGenerator
from src.analysis.binary_search import binary_search_alpha
from src.schedulers.schedulability_test import simulate_preemptive_heft_return_ratio

class ExperimentEngine:
    def __init__(self, iterations=100):
        self.iterations = iterations
        self.base_config = {
            'num_tasks': 20,
            'hi_ratio': 0.5,
            'num_resources': 4,
            'requests_per_resource': 30,
            'csp': 0.5,
            'num_local_cores': 4,
            'num_servers': 2,
            'server_capacity': 16,
            'allow_offload': True,   # کلید جدید
            'edge_only': False       # فقط سرورها
        }

    def _run_single_batch(self, config_override):
        config = self.base_config.copy()
        config.update(config_override)

        sched_count = 0
        qos_sum = 0.0
        alpha_sum = 0.0

        for _ in range(self.iterations):
            task_set = TaskSetGenerator.generate(
                num_tasks=config['num_tasks'],
                num_local_cores=config['num_local_cores'],
                num_servers=config['num_servers'],
                hi_ratio_param=config['hi_ratio'],
                num_resources_param=config['num_resources'],
                req_per_res_param=config['requests_per_resource'],
                csp_param=config['csp'],
                server_capacity=config['server_capacity']
            )

            # محاسبه تعداد هسته‌های مؤثر
            local_cores = task_set.num_local_cores
            server_cores = sum(task_set.servers)  # مجموع ظرفیت همه سرورها
            if config.get('edge_only', False):
                m_eff = server_cores
            elif config.get('allow_offload', True):
                m_eff = local_cores + server_cores
            else:
                m_eff = local_cores

            best_alpha = binary_search_alpha(task_set, m=m_eff)
            is_sched, _, qos = simulate_preemptive_heft_return_ratio(
                task_set, alpha=best_alpha, m=m_eff
            )

            if is_sched:
                sched_count += 1
            qos_sum += qos
            alpha_sum += best_alpha

        avg_sched = (sched_count / self.iterations) * 100
        avg_qos = (qos_sum / self.iterations) * 100
        avg_alpha = alpha_sum / self.iterations
        return avg_sched, avg_qos, avg_alpha

    # (توابع رسم _plot_dual_axis و غیره بدون تغییر از قبل)
    def _plot_dual_axis(self, x, sched, qos, xlabel, title, fname):
        fig, ax1 = plt.subplots(figsize=(10,6))
        ax1.plot(x, sched, 'o-', color='tab:blue', label='Schedulability')
        ax1.set_xlabel(xlabel)
        ax1.set_ylabel('Schedulability (%)', color='tab:blue')
        ax1.set_ylim(-5,105)
        ax2 = ax1.twinx()
        ax2.plot(x, qos, 's--', color='tab:orange', label='QoS')
        ax2.set_ylabel('QoS (%)', color='tab:orange')
        ax2.set_ylim(-5,105)
        plt.title(title)
        plt.savefig(fname+'.png', dpi=300)
        plt.close()
        print(f"\n{title}")
        print("X values:", x)
        print("Schedulability:", sched)
        print("QoS:", qos)

    def _plot_multi_line(self, x, y_dict, xlabel, ylabel, title, fname):
        plt.figure(figsize=(10,6))
        for label, y in y_dict.items():
            plt.plot(x, y, marker='o', label=label)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.title(title)
        plt.legend()
        plt.grid(True, linestyle=':')
        plt.savefig(fname+'.png', dpi=300)
        plt.close()
        print(f"\n{title}")
        print("X values:", x)
        for label, y in y_dict.items():
            print(f"  {label}: {y}")

    def _plot_bar_comparison(self, labels, sched, qos, title, fname):
        x = np.arange(len(labels))
        w = 0.35
        fig, ax = plt.subplots(figsize=(10,6))
        ax.bar(x-w/2, sched, w, label='Schedulability (%)', color='tab:blue')
        ax.bar(x+w/2, qos, w, label='QoS (%)', color='tab:orange')
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylabel('Percentage')
        ax.set_ylim(0,110)
        ax.legend()
        plt.title(title)
        plt.savefig(fname+'.png', dpi=300)
        plt.close()
        print(f"\n{title}")
        print("Labels:", labels)
        print("Schedulability:", sched)
        print("QoS:", qos)

    # آزمایش‌ها
    def run_exp1_hi_ratio(self):
        ratios = np.arange(0.1,1.0,0.1)
        sched, qos = [], []
        for r in tqdm(ratios):
            s,q,_ = self._run_single_batch({'hi_ratio': r})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(ratios, sched, qos, 'HI Ratio', 'Exp1: HI Ratio', 'exp1_hi_ratio')

    def run_exp2_requests_per_resource(self):
        reqs = [10,30,50,80,150]
        sched, qos = [], []
        for r in tqdm(reqs):
            s,q,_ = self._run_single_batch({'requests_per_resource': r})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(reqs, sched, qos, 'Requests/Resource', 'Exp2: Requests per Resource', 'exp2_requests')

    def run_exp3_resource_types(self):
        rts = [2,4,6,8]
        sched, qos = [], []
        for rt in tqdm(rts):
            s,q,_ = self._run_single_batch({'num_resources': rt})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(rts, sched, qos, 'Resource Types', 'Exp3: Resource Types', 'exp3_resource_types')

    def run_exp4_csp(self):
        csps = np.arange(0.1,1.1,0.1)
        sched, qos = [], []
        for csp in tqdm(csps):
            s,q,_ = self._run_single_batch({'csp': csp, 'allow_offload': False})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(csps, sched, qos, 'CSP', 'Exp4: CSP', 'exp4_csp')

    def run_exp5_num_tasks(self):
        tasks = [5,10,15,20,30,40,50]
        sched, qos = [], []
        for t in tqdm(tasks):
            s,q,_ = self._run_single_batch({'num_tasks': t})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(tasks, sched, qos, 'Number of Tasks', 'Exp5: Num Tasks', 'exp5_num_tasks')

    def run_exp6_num_servers(self):
        servers = list(range(1,11))
        sched, qos = [], []
        for s in tqdm(servers):
            sc,qs,_ = self._run_single_batch({'num_servers': s})
            sched.append(sc); qos.append(qs)
        self._plot_dual_axis(servers, sched, qos, 'Number of Servers', 'Exp6: Num Servers', 'exp6_num_servers')

    def run_exp7_server_capacity(self):
        caps = [4,8,16,32,64]
        sched, qos = [], []
        for c in tqdm(caps):
            s,q,_ = self._run_single_batch({'server_capacity': c})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(caps, sched, qos, 'Server Capacity', 'Exp7: Capacity', 'exp7_server_capacity')

    def run_exp8_alpha_vs_csp_and_servers(self):
        csps = np.arange(0.1,1.1,0.1)
        server_counts = [2,4,8]
        alpha_res = {}
        for s in server_counts:
            alphas = []
            for csp in tqdm(csps, desc=f'Servers={s}'):
                _,_,a = self._run_single_batch({'csp': csp, 'num_servers': s, 'allow_offload': False})
                alphas.append(a)
            alpha_res[f'{s} Servers'] = alphas
        self._plot_multi_line(csps, alpha_res, 'CSP', 'Average Alpha', 'Exp8: Alpha vs CSP', 'exp8_alpha')

    def run_exp9_csp_edge_only(self):
        """9. Schedulability & QoS vs CSP (اجرا فقط روی سرورهای لبه)"""
        csps = np.arange(0.1,1.1,0.1)
        sched, qos = [], []
        for csp in tqdm(csps):
            s,q,_ = self._run_single_batch({'csp': csp, 'edge_only': True, 'allow_offload': False})
            sched.append(s); qos.append(q)
        self._plot_dual_axis(csps, sched, qos, 'CSP (Edge Only)', 'Exp9: CSP (Edge Only)', 'exp9_csp_edge_only')

    def run_exp10_offload_comparison(self):
        """10. مقایسه با و بدون واگذاری"""
        labels = ['Without Offloading', 'With Offloading']
        # بدون واگذاری (فقط لوکال)
        s1, q1, _ = self._run_single_batch({'allow_offload': False, 'edge_only': False})
        # با واگذاری
        s2, q2, _ = self._run_single_batch({'allow_offload': True, 'edge_only': False})
        self._plot_bar_comparison(labels, [s1, s2], [q1, q2],
                                  'Exp10: Offloading Comparison', 'exp10_offloading_comparison')

    def run_all_experiments(self):
        self.run_exp1_hi_ratio()
        self.run_exp2_requests_per_resource()
        self.run_exp3_resource_types()
        self.run_exp4_csp()
        self.run_exp5_num_tasks()
        self.run_exp6_num_servers()
        self.run_exp7_server_capacity()
        self.run_exp8_alpha_vs_csp_and_servers()
        self.run_exp9_csp_edge_only()
        self.run_exp10_offload_comparison()
        print("All experiments done.")

if __name__ == "__main__":
    engine = ExperimentEngine(iterations=100)
    engine.run_all_experiments()