import numpy as np


def compute_l2_error(u_num: np.ndarray, u_exact: np.ndarray, dx: float | None = None) -> float:
    """Berechnet die diskrete L2-Fehlernorm: sqrt(dx * sum((u_num - u_exact)^2))."""
    if len(u_num) != len(u_exact):
        raise ValueError("Vektoren u_num und u_exact müssen die gleiche Länge besitzen.")

    if len(u_num) == 0:
        raise ValueError("Vektoren dürfen nicht leer sein.")

    if dx is None:
        dx = 1.0 / len(u_num)

    diff = u_num - u_exact
    return float(np.sqrt(dx * np.sum(diff**2)))
