# Arbeiten mit KI-Coding-Agenten

Dieses Repository enthält Kontextdateien und ein Diagnose-Skript, mit denen Coding-Agenten (zum Beispiel Claude Code oder der GitHub Copilot Agent Mode) kontrolliert eingesetzt werden können. Der Entwickler bleibt für jede Änderung verantwortlich (Human-in-the-Loop).

## 1. Bausteine

| Datei | Zweck |
|---|---|
| [`CLAUDE.md`](../CLAUDE.md) | Build- und Testbefehle, numerische Invarianten und Arbeitsregeln für Agenten |
| [`.github/copilot-instructions.md`](../.github/copilot-instructions.md) | Kurzfassung der Regeln für GitHub Copilot, verweist auf `CLAUDE.md` |
| [`scripts/ci_agent_diagnose.py`](../scripts/ci_agent_diagnose.py) | Führt CTest und pytest aus und erzeugt bei Fehlern einen Prompt mit Fehlerauszug und Regeln |

## 2. Ablauf bei einem Testfehler

1. `python scripts/ci_agent_diagnose.py` ausführen. Das Skript startet CTest und pytest.
2. Bei Fehlern gibt das Skript einen Auszug der fehlgeschlagenen Tests und einen vorbereiteten Prompt aus.
3. Der Entwickler übergibt den Prompt selbst an einen Coding-Agenten.
4. Der Entwickler prüft den Änderungsvorschlag, übernimmt oder verwirft ihn und führt beide Testsuiten erneut aus.

## 3. Rollen als Arbeitsmodi

Die Rollen sind eine Arbeitsweise und keine automatisierten Agenten. Ein Agent bekommt jeweils nur eine Aufgabe.

| Rolle | Aufgabe |
|---|---|
| Entwicklung | Numerische Algorithmen und Performance-Tuning umsetzen |
| Qualitätssicherung | Rand- und Schrankentests (Catch2, pytest) und Mutationstests schreiben |
| Review | Compiler-Warnungen, Linting (`ruff`) und Fehlereingrenzung prüfen |

## 4. Grenzen

- Das Skript ruft **keinen** Agenten auf und ändert keinen Code.
- Es gibt keine automatische Reparatur in der CI.
- Die Kontextdateien reduzieren Fehler, ersetzen aber weder Tests noch Code-Review.

<!-- TODO: Beispiel-Lauf dokumentieren und diesen Kommentar durch den Abschnitt ersetzen:

## 5. Beispiel-Lauf

| Schritt | Ergebnis |
|---|---|
| Eingebauter Fehler | (z. B. Randabstand dx statt dx/2) |
| Fehlgeschlagene Tests | (Name, Meldung) |
| Verwendeter Agent und Modell | (...) |
| Vorschlag des Agenten | (...) |
| Übernommen / verworfen | (...) |
| CI-Lauf nach der Korrektur | (Link) |
-->
