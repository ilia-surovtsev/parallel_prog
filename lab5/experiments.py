import os
import subprocess
import re
import matplotlib.pyplot as plt

base_dir = os.path.dirname(os.path.abspath(__file__))
exe_path = os.path.join(base_dir, "prog1_mandelbrot_threads", "mandelbrot.exe")
plot_path = os.path.join(base_dir, "speedup.png")
txt_path = os.path.join(base_dir, "experiments.txt")

threads = [1, 2, 3, 4, 5, 6, 7, 8, 16]
speedups = []

lines = []
lines.append("=== Результаты экспериментов: Program 1 (Mandelbrot Threads) ===\n")
lines.append("--- View 1 ---")
lines.append(f"{'Потоки':<10} | {'Ускорение':<10}")
lines.append("-" * 23)

for t in threads:
    out = subprocess.check_output([exe_path, "-t", str(t)], text=True)
    m = re.search(r"\((\d+\.\d+)x speedup", out)
    val = float(m.group(1)) if m else 0.0
    speedups.append(val)
    lines.append(f"{t:<10} | {val:.2f}x")

out_v2 = subprocess.check_output([exe_path, "-t", "8", "--view", "2"], text=True)
m_v2 = re.search(r"\((\d+\.\d+)x speedup", out_v2)
val_v2 = float(m_v2.group(1)) if m_v2 else 0.0

lines.append("\n--- View 2 ---")
lines.append(f"{'Потоки':<10} | {'Ускорение':<10}")
lines.append("-" * 23)
lines.append(f"{8:<10} | {val_v2:.2f}x")

report_text = "\n".join(lines)
print(report_text)

with open(txt_path, "w", encoding="utf-8") as f:
    f.write(report_text + "\n")

plt.figure(figsize=(8, 5))
plt.plot(threads, speedups, marker="o", linewidth=2, label="Measured Speedup")
plt.plot(threads, threads, linestyle="--", color="gray", label="Ideal Linear Speedup")
plt.xlabel("Number of Threads")
plt.ylabel("Speedup (x)")
plt.title("Mandelbrot Speedup vs Number of Threads (View 1)")
plt.xticks(threads)
plt.grid(True)
plt.legend()
plt.savefig(plot_path, dpi=150)
print(f"\nТаблица сохранена в: {txt_path}")
print(f"График сохранён в: {plot_path}")
