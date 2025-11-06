# AI Bodybuilding Coach

Eine leichtgewichtige Coaching-App, die Trainings- und Ernährungspläne anhand einiger weniger Angaben generiert. Der Coach kombiniert bewährte Trainingsprinzipien mit regelbasierter "AI"-Logik, um Empfehlungen für unterschiedliche Ziele wie Aufbau, Diät oder Recomposition bereitzustellen.

## Features

- 📊 Berechnet Grundumsatz (BMR), Gesamtenergiebedarf (TDEE) und individuelle Makroziele.
- 🏋️‍♀️ Erstellt intelligente Trainingssplits (Full Body, Upper/Lower, Push/Pull/Legs) basierend auf Trainingshäufigkeit und Erfahrungslevel.
- 🍽️ Liefert skalierte Mahlzeitenpläne inklusive Hydrations- und Supplementationsempfehlungen.
- 🧠 Generiert wöchentliche Fokusbereiche und Regenerationshinweise zur langfristigen Progression.
- 🤖 Liefert KI-gestützte Empfehlungen zur Trainingsintensität (RPE), Satzzahl und Deload-Häufigkeit anhand eines lernenden Modells.
- 🖥️ CLI-Tool mit Option, den Bericht als Textdatei zu exportieren.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Schnellstart: Download & Ausführung

1. **Code herunterladen:** Lade das Repository als ZIP von GitHub herunter oder klone es per Git:

   ```bash
   curl -L https://codeload.github.com/<dein-benutzername>/ai-coach/zip/refs/heads/main -o ai-coach.zip
   unzip ai-coach.zip
   cd ai-coach-main
   ```

2. **Automatisches Setup:** Das Skript `scripts/bootstrap_and_run.sh` legt eine virtuelle Umgebung an, installiert alle Abhängigkeiten und führt den Coach direkt aus.

   ```bash
   bash scripts/bootstrap_and_run.sh "Alex" 28 male 180 82 bulk 5 --experience intermediate
   ```

   Ohne Argumente zeigt das Skript eine kurze Hilfe an.

   > ℹ️ Offline-Umgebungen: Falls kein Internetzugang besteht, kann `pip install --no-build-isolation -e .` helfen, vorhandene lokale Pakete zu verwenden.

3. **Manuelle Installation:** Alternativ kannst du der Installationsanleitung oben folgen und anschließend die CLI wie unten beschrieben nutzen.

## Nutzung

1. **Virtuelle Umgebung aktivieren** (siehe Abschnitt Installation).
2. **CLI im Editiermodus installieren** – dadurch steht der Konsolenbefehl zur Verfügung:

   ```bash
   pip install -e .
   ```

3. **Coaching-Report erzeugen**:

   ```bash
   ai-coach "Alex" 28 male 180 82 bulk 5 \
     --experience intermediate \
     --body-fat-percent 15 \
     --dietary-preference pescatarian \
     --output alex_report.txt
   ```

   Der Befehl erstellt ein Profil für "Alex", generiert Trainings- und Ernährungspläne und speichert den Report als `alex_report.txt`. Ohne `--output` wird der Bericht direkt im Terminal angezeigt.

> 💡 **Tipp:** Wenn du das Paket nicht installieren möchtest, kannst du die CLI alternativ direkt über das Modul ausführen:
>
> ```bash
> python -m ai_coach.cli "Alex" 28 male 180 82 bulk 5
> ```

Zur Inspiration findest du eine vollständig ausgefüllte Beispielausgabe im Ordner `examples/`.

## Entwicklung & Tests

```bash
pytest
```

## Projektstruktur

```
ai_coach/
  cli.py            # Kommandozeilen-Interface
  coach.py          # Orchestrierung von Training & Ernährung
  nutrition.py      # Mahlzeitenplanung
  profile.py        # Athletenprofil & Berechnungen
  training.py       # Trainingsplan-Logik
```

## Lizenz

Dieses Projekt wurde als Demonstration erstellt und steht ohne spezifische Lizenzbedingungen zur Verfügung.
