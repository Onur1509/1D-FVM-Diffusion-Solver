"""Postprocessing package for 1D FVM Heat Solver."""
from .io import load_simulation_csv
from .metrics import compute_l2_error

__all__ = ["load_simulation_csv", "compute_l2_error"]
