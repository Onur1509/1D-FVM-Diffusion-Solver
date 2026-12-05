# Workflow für KI-Coding-Agenten (Human-in-the-Loop)

In diesem Repository werden Coding-Agenten (z. B. Claude Code, GitHub Copilot Agent Mode) über strukturierte Kontextrichtlinien und ein halbautomatisches Diagnosewerkzeug eingebunden.

---

## 1. Kontextsteuerung über `CLAUDE.md`

Autonome und teilautonome Agenten benötigen klare Systemgrenzen. In `CLAUDE.md` sind verbindlich hinterlegt:
* Build- und Testbefehle für C++ (CMake, CTest) und Python (Ruff, Pytest).
* Numerische Invarianten (Zero-Allocation in der Zeitschleife, Randabstand $\Delta x / 2$, Stabilitätsgrenze).
* Qualitätsstandards (Compiler-Flags `-Wall -Wextra -Wpedantic`).

---

## 2. Strukturierte Rollentrennung

Beim Entwurf und Refactoring wird zwischen drei Rollen unterschieden:
1. **Entwickler-Rolle:** Implementierung numerischer Algorithmen und Performance-Tuning.
2. **QA-Rolle:** Gezielte Erstellung von Rand- und Schrankentests (Catch2, Pytest) sowie Mutationstests.
3. **Review-Rolle:** Analyse von Compiler-Warnungen, Linting (`ruff`) und Fehlereingrenzung.

---

## 3. Fehlerdiagnose mit `scripts/ci_agent_diagnose.py`

Scheitert ein Testlauf lokal oder in der CI:
1. Extrahiert das Skript die relevanten Fehlerauszüge aus CTest und Pytest.
2. Es generiert einen fokussierten Prompt unter Einbindung der Richtlinien aus `CLAUDE.md`.
3. Der Entwickler übergibt den Prompt an den Coding-Agenten, reviewt die vorgeschlagene Änderung und verifiziert den Fix.
