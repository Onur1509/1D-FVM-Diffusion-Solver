import subprocess
from pathlib import Path

import pytest

from heat_postprocess.io import load_simulation_csv
from heat_postprocess.metrics import compute_l2_error


def test_cpp_python_end_to_end_pipeline(tmp_path):
    repo_root = Path(__file__).resolve().parent.parent.parent
    executable = repo_root / "build" / "heat1d"

    assert executable.is_file(), f"Binary nicht gefunden: {executable}. Build erforderlich!"

    csv_output = tmp_path / "integration_result.csv"

    # N=160 rechnen
    cmd = [str(executable), "160", "0.1", "0.5", str(csv_output)]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    assert result.returncode == 0

    # C++ Output-Fehler parsen
    cpp_error = None
    for line in result.stdout.splitlines():
        if "L2-Fehler (C++):" in line:
            cpp_error = float(line.split(":")[1].strip())
            break
    assert cpp_error is not None

    # Python berechnet Fehler aus CSV
    data = load_simulation_csv(csv_output)
    python_error = compute_l2_error(data["u_numerisch"], data["u_exakt"])

    # Mit 17 Stellen Genauigkeit müssen C++ und Python praktisch identisch sein!
    assert python_error == pytest.approx(cpp_error, rel=1e-5)
