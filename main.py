import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Step:
    values: List[int]
    message: str
    active: List[int]
    sorted_from: Optional[int] = None


def bubble_steps(data: List[int]) -> List[Step]:
    a = data[:]
    steps = [Step(a[:], "初始数据。冒泡排序从左向右比较相邻元素。", [])]
    n = len(a)
    for end in range(n - 1, 0, -1):
        swapped = False
        for j in range(end):
            steps.append(Step(a[:], f"比较相邻元素 {a[j]} 和 {a[j + 1]}。", [j, j + 1], end + 1))
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                steps.append(Step(a[:], f"前一个元素较大，交换后得到 {a}。", [j, j + 1], end + 1))
            else:
                steps.append(Step(a[:], "顺序正确，不需要交换。", [j, j + 1], end + 1))
        steps.append(Step(a[:], f"第 {n - end} 趟结束，当前未排序区最大值已到达末尾。", [], end))
        if not swapped:
            steps.append(Step(a[:], "本趟没有发生交换，数组已经有序，提前结束。", [], 0))
            break
    steps.append(Step(a[:], f"排序完成：{a}", [], 0))
    return steps


def selection_steps(data: List[int]) -> List[Step]:
    a = data[:]
    steps = [Step(a[:], "初始数据。选择排序每趟寻找未排序区的最小值。", [])]
    n = len(a)
    for i in range(n - 1):
        min_idx = i
        steps.append(Step(a[:], f"第 {i + 1} 趟开始，暂定位置 {i} 的 {a[i]} 为最小值。", [i], i))
        for j in range(i + 1, n):
            steps.append(Step(a[:], f"比较当前最小值 {a[min_idx]} 与 {a[j]}。", [min_idx, j], i))
            if a[j] < a[min_idx]:
                min_idx = j
                steps.append(Step(a[:], f"发现更小元素 {a[min_idx]}，更新最小值位置。", [min_idx], i))
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
            steps.append(Step(a[:], f"将最小值放到位置 {i}，交换后为 {a}。", [i, min_idx], i + 1))
        else:
            steps.append(Step(a[:], f"位置 {i} 已经是本趟最小值，无需交换。", [i], i + 1))
    steps.append(Step(a[:], f"排序完成：{a}", [], 0))
    return steps


def insertion_steps(data: List[int]) -> List[Step]:
    a = data[:]
    steps = [Step(a[:], "初始数据。插入排序把第一个元素视为已排序区。", [], 1 if len(a) else 0)]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        steps.append(Step(a[:], f"取出关键字 {key}，准备插入已排序区。", [i], i))
        while j >= 0:
            steps.append(Step(a[:], f"比较关键字 {key} 与前一个元素 {a[j]}。", [j, j + 1], i))
            if a[j] > key:
                a[j + 1] = a[j]
                steps.append(Step(a[:], f"{a[j]} 大于 {key}，将其向右移动一位。", [j, j + 1], i))
                j -= 1
            else:
                break
        a[j + 1] = key
        steps.append(Step(a[:], f"将关键字 {key} 插入位置 {j + 1}，当前数组为 {a}。", [j + 1], i + 1))
    steps.append(Step(a[:], f"排序完成：{a}", [], 0))
    return steps


ALGORITHMS = {
    "冒泡排序": (bubble_steps, "最好 O(n)，平均/最坏 O(n²)；空间 O(1)；稳定"),
    "选择排序": (selection_steps, "最好/平均/最坏 O(n²)；空间 O(1)；通常不稳定"),
    "插入排序": (insertion_steps, "最好 O(n)，平均/最坏 O(n²)；空间 O(1)；稳定"),
}


class SortingVisualizer:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("排序算法可视化探索器")
        self.root.geometry("900x650")
        self.root.minsize(720, 540)
        self.steps: List[Step] = []
        self.index = 0
        self.after_id = None
        self.original: List[int] = []
        self._build_ui()
        self._load_steps()

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill=tk.BOTH, expand=True)

        ttk.Label(outer, text="排序算法可视化探索器", font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w")
        ttk.Label(outer, text="观察比较、交换、移动和插入，而不只是查看最终结果。",
                  font=("Microsoft YaHei UI", 10)).pack(anchor="w", pady=(2, 12))

        controls = ttk.Frame(outer)
        controls.pack(fill=tk.X, pady=4)
        ttk.Label(controls, text="输入整数：").pack(side=tk.LEFT)
        self.input_var = tk.StringVar(value="8, 3, 5, 1, 7")
        ttk.Entry(controls, textvariable=self.input_var, width=30).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(controls, text="算法：").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="冒泡排序")
        ttk.Combobox(controls, textvariable=self.algo_var, values=list(ALGORITHMS),
                     state="readonly", width=12).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(controls, text="载入 / 重置", command=self._load_steps).pack(side=tk.LEFT)

        self.canvas = tk.Canvas(outer, height=300, background="white", highlightthickness=1,
                                highlightbackground="#D0D7DE")
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=12)
        self.canvas.bind("<Configure>", lambda _e: self._draw())

        self.message_var = tk.StringVar()
        ttk.Label(outer, textvariable=self.message_var, wraplength=850,
                  font=("Microsoft YaHei UI", 11), foreground="#174A6E").pack(fill=tk.X, pady=4)

        self.progress_var = tk.StringVar()
        ttk.Label(outer, textvariable=self.progress_var).pack(anchor="w")

        buttons = ttk.Frame(outer)
        buttons.pack(fill=tk.X, pady=8)
        ttk.Button(buttons, text="上一步", command=self.previous).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(buttons, text="下一步", command=self.next).pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="自动播放", command=self.play).pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="暂停", command=self.pause).pack(side=tk.LEFT, padx=6)
        ttk.Button(buttons, text="重置", command=self.reset).pack(side=tk.LEFT, padx=6)

        self.complexity_var = tk.StringVar()
        ttk.Label(outer, textvariable=self.complexity_var, foreground="#555").pack(anchor="w", pady=(4, 0))

    def _parse_input(self):
        raw = self.input_var.get().strip()
        if not raw:
            raise ValueError("请输入至少一个整数。")
        try:
            values = [int(part.strip()) for part in raw.split(",")]
        except ValueError:
            raise ValueError("输入格式不正确，请使用逗号分隔的整数，例如：8, 3, 5。")
        if len(values) > 20:
            raise ValueError("为了保证图形清晰，请输入不超过 20 个整数。")
        return values

    def _load_steps(self):
        self.pause()
        try:
            self.original = self._parse_input()
        except ValueError as exc:
            messagebox.showerror("输入错误", str(exc))
            return
        algorithm, description = ALGORITHMS[self.algo_var.get()]
        self.steps = algorithm(self.original)
        self.index = 0
        self.complexity_var.set(f"{self.algo_var.get()}复杂度提示：{description}")
        self._show_step()

    def _show_step(self):
        if not self.steps:
            return
        step = self.steps[self.index]
        self.message_var.set(step.message)
        self.progress_var.set(f"步骤：{self.index + 1} / {len(self.steps)}    当前数据：{step.values}")
        self._draw()

    def _draw(self):
        if not hasattr(self, "canvas") or not self.steps:
            return
        self.canvas.delete("all")
        step = self.steps[self.index]
        values = step.values
        width = max(self.canvas.winfo_width(), 300)
        height = max(self.canvas.winfo_height(), 180)
        if not values:
            return
        max_abs = max(max(abs(v) for v in values), 1)
        margin_x, margin_y = 35, 28
        usable_w = width - 2 * margin_x
        usable_h = height - 2 * margin_y - 25
        slot = usable_w / len(values)
        bar_w = max(8, slot * 0.62)
        baseline = height - margin_y - 20
        self.canvas.create_line(margin_x, baseline, width - margin_x, baseline, fill="#7A8793")

        for i, value in enumerate(values):
            bar_h = (abs(value) / max_abs) * usable_h
            x0 = margin_x + i * slot + (slot - bar_w) / 2
            x1 = x0 + bar_w
            y0 = baseline - bar_h
            if i in step.active:
                fill = "#E67E22"
            elif step.sorted_from == 0:
                fill = "#2E8B57"
            elif step.sorted_from is not None:
                # 冒泡排序的已排序区在右侧；选择/插入排序的已排序区在左侧。
                is_sorted = (i >= step.sorted_from) if self.algo_var.get() == "冒泡排序" else (i < step.sorted_from)
                fill = "#2E8B57" if is_sorted else "#4C91C7"
            else:
                fill = "#4C91C7"
            self.canvas.create_rectangle(x0, y0, x1, baseline, fill=fill, outline="")
            self.canvas.create_text((x0 + x1) / 2, max(12, y0 - 12), text=str(value),
                                    font=("Arial", 10, "bold"))
            self.canvas.create_text((x0 + x1) / 2, baseline + 12, text=str(i),
                                    fill="#555", font=("Arial", 8))
        self.canvas.create_text(margin_x, 10, anchor="w",
                                text="橙色：当前操作元素    绿色：已排序区域提示    蓝色：其他元素",
                                fill="#555", font=("Microsoft YaHei UI", 9))

    def next(self):
        self.pause()
        if self.index < len(self.steps) - 1:
            self.index += 1
            self._show_step()

    def previous(self):
        self.pause()
        if self.index > 0:
            self.index -= 1
            self._show_step()

    def reset(self):
        self.pause()
        self.index = 0
        self._show_step()

    def play(self):
        if self.after_id is None and self.index < len(self.steps) - 1:
            self._play_tick()

    def _play_tick(self):
        if self.index < len(self.steps) - 1:
            self.index += 1
            self._show_step()
            self.after_id = self.root.after(850, self._play_tick)
        else:
            self.after_id = None

    def pause(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None


def main():
    root = tk.Tk()
    SortingVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
