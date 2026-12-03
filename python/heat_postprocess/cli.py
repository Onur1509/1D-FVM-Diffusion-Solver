import argparse
import sys

import matplotlib.pyplot as plt

from .io import load_simulation_csv
from .metrics import compute_l2_error


def main():
    parser = argparse.ArgumentParser(description="Auswertung der 1D-FVM Simulationsergebnisse")
    parser.add_argument("csv_file", type=str, help="Pfad zur CSV-Ergebnisdatei")
    parser.add_argument("--plot", type=str, default=None, help="Dateiname für den Ergebnisplot")
    args = parser.parse_args()

    try:
        data = load_simulation_csv(args.csv_file)
        err = compute_l2_error(data["u_numerisch"], data["u_exakt"])
        print(f"[Python-Auswertung] Datei: {args.csv_file}")
        print(f"[Python-Auswertung] Datenpunkte: {len(data['x'])}")
        print(f"[Python-Auswertung] L2-Fehlernorm: {err:.6e}")

        if args.plot:
            plt.figure(figsize=(8, 5))
            plt.plot(
                data["x"],
                data["u_numerisch"],
                "o-",
                label="Numerische Lösung (FVM)",
                markersize=4,
            )
            plt.plot(data["x"], data["u_exakt"], "--", label="Analytische Lösung", linewidth=2)
            plt.xlabel("Koordinate x")
            plt.ylabel("Temperatur / Konzentration u")
            plt.title(f"1D FVM Wärmeleitungslöser (L2-Fehler: {err:.2e})")
            plt.grid(True, linestyle=":", alpha=0.6)
            plt.legend()
            plt.tight_layout()
            plt.savefig(args.plot, dpi=300)
            print(f"[Python-Auswertung] Plot erfolgreich gespeichert: {args.plot}")

    except Exception as e:
        print(f"Fehler bei der Auswertung: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
