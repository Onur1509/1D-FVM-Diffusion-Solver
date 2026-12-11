#!/usr/bin/env python3
"""CI Diagnostic Tool & Agent Prompt Generator.

Extrahiert Fehlerprotokolle aus CTest und Pytest und strukturiert
präzise Reparatur-Prompts für Coding-Agenten (Human-in-the-Loop).
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str]) -> tuple[int, str]:
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode, res.stdout + "\n" + res.stderr


def diagnose_failures() -> int:
    print("=" * 65)
    print("CI Diagnostic Tool: CTest- und Pytest-Analyse")
    print("=" * 65)

    repo_root = Path(__file__).resolve().parent.parent

    # 1. CTest ausführen
    print("[1/2] Prüfe C++ Tests (CTest)...")
    ctest_code, ctest_out = run_command(
        ["ctest", "--test-dir", str(repo_root / "build"), "--output-on-failure"]
    )

    # 2. Pytest ausführen
    print("[2/2] Prüfe Python Tests (Pytest)...")
    pytest_code, pytest_out = run_command(["pytest", str(repo_root / "python" / "tests")])

    if ctest_code == 0 and pytest_code == 0:
        print("\nAlle Tests bestanden! Keine Fehlerdiagnose erforderlich.")
        return 0

    print("\nFehler in Testsuite erkannt! Extrahiere Diagnose für Coding-Agent...\n")

    diagnosis = []
    if ctest_code != 0:
        diagnosis.append("--- CTest Fehlerauszug ---")
        for line in ctest_out.splitlines():
            if "FAILED" in line or "Failure" in line or "exception" in line.lower():
                diagnosis.append(line)

    if pytest_code != 0:
        diagnosis.append("\n--- Pytest Fehlerauszug ---")
        for line in pytest_out.splitlines():
            if line.startswith("FAILED") or "AssertionError" in line:
                diagnosis.append(line)

    error_summary = "\n".join(diagnosis)
    print(error_summary)

    print("\n" + "=" * 65)
    print("Generierter Prompt für Coding-Agent (z. B. Claude Code / Copilot):")
    print("=" * 65)
    prompt = f"""
[AGENT INSTRUCTION: NUMERICAL BUGFIX]
Kontextdatei: CLAUDE.md
Aufgetretene Fehler in der Testsuite:

{error_summary}

Anforderung:
1. Analysiere die betroffene Datei in 'src/' oder 'python/'.
2. Beachte die Invarianten aus CLAUDE.md:
   - Randflächenabstand dx/2 bei Finite-Volumen-Flüssen
   - Stabilitätsgrenze alpha * dt / dx^2 <= 0.5
   - Zero-Allocation in der Zeitschleife
3. Behebe den Fehler und verifiziere mit 'ctest' und 'pytest'.
"""
    print(prompt)
    print("=" * 65)
    return 1


if __name__ == "__main__":
    sys.exit(diagnose_failures())