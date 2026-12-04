#!/usr/bin/env python3
"""
CI Diagnostic Agent & Multi-Role Orchestrator
Demonstriert die automatisierte Analyse fehlschlagender CI-Läufe (CTest / Pytest)
und die Strukturierung von Reparatur-Prompts für Coding-Agenten.
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str]) -> tuple[int, str]:
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode, res.stdout + "\n" + res.stderr


def diagnose_failures():
    print("=" * 65)
    print("🤖 CI Diagnostic & Agent Orchestrator gestartet")
    print("=" * 65)

    repo_root = Path(__file__).resolve().parent.parent

    # 1. CTest ausführen
    print("[1/2] Prüfe C++ Tests (CTest)...")
    ctest_code, ctest_out = run_command(["ctest", "--test-dir", str(repo_root / "build"), "--output-on-failure"])

    # 2. Pytest ausführen
    print("[2/2] Prüfe Python Tests (Pytest)...")
    pytest_code, pytest_out = run_command(["pytest", str(repo_root / "python" / "tests")])

    if ctest_code == 0 and pytest_code == 0:
        print("\n✅ Alle Tests grün! Kein Eingriff durch Coding-Agenten erforderlich.")
        return 0

    print("\n❌ CI-Fehler detektiert! Starte Agent-Diagnose...\n")

    # Fehleranalyse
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

    # Strukturierter Agent-Prompt (Orchestrierung)
    print("\n" + "=" * 65)
    print("📋 Generierter Reparatur-Auftrag für den 'Numerical-Developer'-Agenten:")
    print("=" * 65)
    prompt = f"""
[AGENT ROLE: NUMERICAL DEVELOPER]
Kontext: CLAUDE.md
Problem: Die CI-Pipeline ist mit folgendem Fehler fehlgeschlagen:

{error_summary}

Aufgabe:
1. Identifiziere die fehlerhafte Datei in 'src/' oder 'python/'.
2. Beachte das mathematische Modell:
   - Randabstand dx/2 in Finite-Volumen-Flüssen
   - Stabilitätskriterium alpha * dt / dx^2 <= 0.5
3. Führe die Reparatur durch und stelle sicher, dass 'ctest' und 'pytest' wieder grün sind.
"""
    print(prompt)
    print("=" * 65)
    return 1


if __name__ == "__main__":
    sys.exit(diagnose_failures())
