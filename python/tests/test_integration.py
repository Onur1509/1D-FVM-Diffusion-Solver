import subprocess
from pathlib import Path

import pytest

from heat_postprocess.io import load_simulation_csv
from heat_postprocess.metrics import compute_l2_error


def test_cpp_python_end_to_end_pipeline(tmp_path):
    """Integrationstest:

    1. C++-Executable 'heat1d' wird aufgerufen und schreibt CSV.
    2. Python liest die CSV ein und validiert die Fehlertoleranz.
    """
    repo_root = Path(__file__).resolve().parent.parent.parent
    executable = repo_root / "build" / "heat1d"

    if not executable.is_file():
        pytest.skip("C++ Executable 'heat1d' nicht im build/-Ordner gefunden.")

    csv_output = tmp_path / "integration_result.csv"

    # C++ Solver ausführen: 80 Zellen, alpha=0.1, t_end=0.5
    cmd = [str(executable), "80", "0.1", "0.5", str(csv_output)]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    assert result.returncode == 0
    assert csv_output.is_file()

    # Python-Schnittstelle liest und prüft
    data = load_simulation_csv(csv_output)
    assert len(data["x"]) == 80

    err = compute_l2_error(data["u_numerisch"], data["u_exakt"])
    # Für N=80 muss der Fehler sicher unter 1.0e-4 liegen
    assert err < 1.0e-4 
