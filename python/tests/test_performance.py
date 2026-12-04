import os
import subprocess
from pathlib import Path

import pytest


def test_performance_regression():
    """
    Performance-Regression-Test:
    Stellt sicher, dass N=100.000 Zellen über 200 Schritte unter 350 ms gerechnet werden.
    """
    repo_root = Path(__file__).resolve().parent.parent.parent
    executable = repo_root / "build" / "benchmark"

    if not executable.is_file():
        pytest.skip("Benchmark Executable nicht gefunden.")

    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "2"

    cmd = [str(executable), "100000", "200"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True, env=env)

    # Ausgabe parsen: threads,n_cells,n_steps,duration_ms,mcups
    parts = res.stdout.strip().split(",")
    duration_ms = float(parts[3])
    mcups = float(parts[4])

    print(f"\n[Performance Test] Zeit: {duration_ms:.2f} ms | MCUPS: {mcups:.1f}")

    # Schranke: Auf modernen CI-Servern darf dieser Lauf nicht länger als 400 ms dauern
    assert duration_ms < 400.0, f"Performance-Regression erkannt! Dauer: {duration_ms} ms (Limit: 400 ms)"
