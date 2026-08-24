# OpenAI API Quickstart - Python example app

This is an example pet name generator app used in the OpenAI API [quickstart tutorial](https://beta.openai.com/docs/quickstart). It uses the [Flask](https://flask.palletsprojects.com/en/2.0.x/) web framework. Check out the tutorial or follow the instructions below to get set up.

## Setup

1. If you don’t have Python installed, [install it from here](https://www.python.org/downloads/)

2. Clone this repository

3. Navigate into the project directory

   ```bash
   $ cd openai-quickstart-python
   ```

4. Create a new virtual environment

   ```bash
   $ python -m venv venv
   $ . venv/bin/activate
   ```

5. Install the requirements

   ```bash
   $ pip install -r requirements.txt
   ```

6. Make a copy of the example environment variables file

   ```bash
   $ cp .env.example .env
   ```

7. Add your [API key](https://beta.openai.com/account/api-keys) to the newly created `.env` file

8. Run the app

   ```bash
   $ flask run
   ```

You should now be able to access the app at [http://localhost:5000](http://localhost:5000)! For the full context behind this example app, check out the [tutorial](https://beta.openai.com/docs/quickstart).

## Kleines WMS (Warehouse Management System)

Dieses Repository enthält zusätzlich ein eigenständiges, kleines Lagerverwaltungssystem (WMS) unter `wms/`. Es benötigt keinen OpenAI API-Key und nutzt eine lokale SQLite-Datenbank.

Funktionen:

- Artikelverwaltung (SKU, Name, Beschreibung, Mindestbestand)
- Lagerplatzverwaltung
- Wareneingang und Warenausgang buchen (mit Bestandsprüfung beim Ausgang)
- Bestandsübersicht je Artikel/Lagerplatz
- Bewegungshistorie
- Dashboard mit Kennzahlen und Warnung bei Unterschreitung des Mindestbestands

### Starten

```bash
$ pip install -r requirements.txt
$ python wms_app.py
```

Die App läuft dann unter [http://localhost:5000](http://localhost:5000). Die SQLite-Datenbank wird beim ersten Start automatisch unter `instance/wms.sqlite3` angelegt.

Alternativ mit Flask CLI:

```bash
$ export FLASK_APP=wms_app
$ flask run
```

Um die Datenbank zurückzusetzen (alle Daten gehen verloren):

```bash
$ export FLASK_APP=wms_app
$ flask init-db
```
