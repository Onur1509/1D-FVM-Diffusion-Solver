import os
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def run_benchmark(executable: Path, threads: int, n_cells: int, n_steps: int) -> tuple[float, float]:
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = str(threads)
    cmd = [str(executable), str(n_cells), str(n_steps)]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True, env=env)
    
    # Ausgabe parsen: threads,n_cells,n_steps,duration_ms,mcups
    parts = res.stdout.strip().split(",")
    duration_ms = float(parts[3])
    mcups = float(parts[4])
    return duration_ms, mcups


def main():
    repo_root = Path(__file__).resolve().parent.parent
    executable = repo_root / "build" / "benchmark"

    if not executable.is_file():
        print(f"Fehler: Benchmark-Executable nicht gefunden unter {executable}", file=sys.stderr)
        sys.exit(1)

    n_cells = 200000
    n_steps = 500
    thread_counts = [1, 2, 4]

    # Falls das System mehr Kerne hat (z. B. 8), nehmen wir 8 mit auf:
    cpu_count = os.cpu_count() or 4
    if cpu_count >= 8 and 8 not in thread_counts:
        thread_counts.append(8)

    print("=" * 65)
    print(f"OpenMP Skalierungs-Benchmark (N={n_cells}, Schritte={n_steps})")
    print("=" * 65)
    print(f"{'Threads':<8} | {'Zeit (ms)':<10} | {'Speedup':<9} | {'Effizienz':<10} | {'MCUPS':<10}")
    print("-" * 65)

    times = []
    mcups_list = []

    for t in thread_counts:
        duration_ms, mcups = run_benchmark(executable, t, n_cells, n_steps)
        times.append(duration_ms)
        mcups_list.append(mcups)

    t_1 = times[0]
    speedups = [t_1 / t for t in times]
    efficiencies = [(s / p) * 100.0 for s, p in zip(speedups, thread_counts)]

    for p, t, s, e, m in zip(thread_counts, times, speedups, efficiencies, mcups_list):
        print(f"{p:<8} | {t:<10.2f} | {s:<8.2f}x | {e:<9.1f}% | {m:<10.1f}")
    print("=" * 65)

    # Plot erstellen (Zwei Subplots: Speedup & Effizienz)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # 1. Subplot: Speedup
    ax1.plot(thread_counts, speedups, "o-", label="Gemessener Speedup", linewidth=2, color="#1A5276")
    ax1.plot(thread_counts, thread_counts, "--", label="Idealer linearer Speedup", color="gray", alpha=0.7)
    ax1.set_xlabel("Anzahl OpenMP-Threads")
    ax1.set_ylabel("Speedup S(p)")
    ax1.set_title("OpenMP Starker Speedup (Strong Scaling)")
    ax1.set_xticks(thread_counts)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend()

    # 2. Subplot: Parallele Effizienz
    ax2.plot(thread_counts, efficiencies, "s-", label="Effizienz E(p)", linewidth=2, color="#27AE60")
    ax2.axhline(100.0, linestyle="--", color="gray", alpha=0.7)
    ax2.set_xlabel("Anzahl OpenMP-Threads")
    ax2.set_ylabel("Effizienz (%)")
    ax2.set_title("Parallele Effizienz E(p)")
    ax2.set_xticks(thread_counts)
    ax2.set_ylim(0, 115)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend()

    plt.tight_layout()
    output_plot = repo_root / "scaling_benchmark.png"
    plt.savefig(output_plot, dpi=300)
    print(f"\n[Info] Skalierungs-Diagramm erfolgreich gespeichert: {output_plot}")


if __name__ == "__main__":
    main()
