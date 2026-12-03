import numpy as np
import pytest

from heat_postprocess.io import load_simulation_csv
from heat_postprocess.metrics import compute_l2_error


def test_l2_error_zero_for_identical():
    u = np.array([0.5, 0.8, 0.5])
    assert compute_l2_error(u, u) == pytest.approx(0.0)


def test_l2_error_known_value():
    u_num = np.array([1.0, 1.0])
    u_exact = np.array([0.0, 0.0])
    # dx = 1/2 = 0.5. diff^2 = [1, 1], sum = 2. sqrt(0.5 * 2) = 1.0
    assert compute_l2_error(u_num, u_exact, dx=0.5) == pytest.approx(1.0)


def test_l2_error_length_mismatch():
    with pytest.raises(ValueError, match="gleiche Länge"):
        compute_l2_error(np.array([1.0]), np.array([1.0, 2.0]))


def test_load_csv_valid(tmp_path):
    csv_file = tmp_path / "valid.csv"
    csv_file.write_text("x,u_numerisch,u_exakt\n0.1,0.5,0.5\n0.2,0.8,0.8\n")
    data = load_simulation_csv(csv_file)
    assert "x" in data
    assert len(data["x"]) == 2


def test_load_csv_missing_columns(tmp_path):
    csv_file = tmp_path / "invalid_header.csv"
    csv_file.write_text("x,u_numerisch\n0.1,0.5\n")
    with pytest.raises(ValueError, match="Fehlende Spalte"):
        load_simulation_csv(csv_file)


def test_load_csv_contains_nan(tmp_path):
    csv_file = tmp_path / "nan_data.csv"
    csv_file.write_text("x,u_numerisch,u_exakt\n0.1,NaN,0.5\n")
    with pytest.raises(ValueError, match="Numerische Anomalie"):
        load_simulation_csv(csv_file)
