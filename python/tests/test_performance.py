import os
import subprocess
from pathlib import Path


def test_performance_regression():
    repo_root = Path(__file__).resolve().parent.parent.parent
    executable = repo_root / "build" / "benchmark"

    assert executable.is_file(), f"Benchmark nicht gefunden: {executable}"

    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "2"

    cmd = [str(executable), "100000", "200"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True, env=env)

    parts = res.stdout.strip().split(",")
    duration_ms = float(parts[3])

    # Großzügiger Grenzwert für geteilte CI-Runner (1.5 Sekunden), fängt nur grobe Endlosschleifen/Regressionen ab
    assert duration_ms < 1500.0, f"Performance-Regression! Dauer: {duration_ms} ms"
