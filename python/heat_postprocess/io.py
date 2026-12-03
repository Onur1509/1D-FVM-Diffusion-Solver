from pathlib import Path

import numpy as np

REQUIRED_COLUMNS = ["x", "u_numerisch", "u_exakt"]


def load_simulation_csv(filepath: str | Path) -> dict[str, np.ndarray]:
    """Liest die Simulationsergebnisse des C++-Lösers ein und validiert die Daten."""
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"Ergebnisdatei nicht gefunden: {path}")

    with open(path, "r", encoding="utf-8") as f:
        header_line = f.readline().strip()

    headers = [col.strip() for col in header_line.split(",")]
    for col in REQUIRED_COLUMNS:
        if col not in headers:
            raise ValueError(f"Fehlende Spalte in CSV: '{col}'. Gefunden: {headers}")

    # ndmin=2 garantiert, dass auch eine einzelne Zeile als 2D-Matrix (1, N) geladen wird
    data = np.genfromtxt(path, delimiter=",", skip_header=1, ndmin=2)
    if data.size == 0 or data.shape[0] == 0:
        raise ValueError("CSV-Datei enthält keine gültigen Datenzeilen.")

    col_map = {col: data[:, i] for i, col in enumerate(headers)}

    for col, values in col_map.items():
        if np.isnan(values).any() or np.isinf(values).any():
            raise ValueError(f"Numerische Anomalie (NaN oder Inf) in Spalte '{col}' entdeckt.")

    return col_map
