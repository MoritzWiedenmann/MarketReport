# MarketReport – MarktRadar

Lokale Webanwendung für Monatsberichte aus Politik und Regulierung, Ausschreibungs-Screenings und eigenen Angebotsdaten. Python/Flask und SQLite in `main.py`, JavaScript ohne Build-Schritt in `static/app.js`.

![Marktübersicht mit fiktiven Beispieldaten](docs/marktuebersicht.png)

## Lokal starten

Benötigt Python 3.11 oder neuer mit `venv` und SQLite ab 3.35. Im Repository-Verzeichnis:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Unter Windows PowerShell stattdessen `py -m venv .venv` und `.\.venv\Scripts\Activate.ps1` verwenden. Danach im Browser [http://127.0.0.1:8000](http://127.0.0.1:8000) öffnen. `PORT` überschreibt den Port, `MARKET_DB` den Pfad der SQLite-Datei (Standard `instance/markt.sqlite3`).

**Einsatzgrenze:** Für lokale Nutzung durch eine Person. Keine Anmeldung, Berechtigungen oder Verschlüsselung der Datenbank durch die Anwendung. Den Entwicklungsserver nicht im Netz freigeben. Vor dem Einsatz mit vertraulichen Daten Zugriffsschutz, Aufbewahrung und Sicherung der Datenbank und Exporte klären. Die Trennung von Demo und eigenen Daten ist kein Zugriffsschutz.

## Vom Eintrag zum Bericht

1. Beim ersten Aufruf siehst du **Demodaten** (`demo.py`). Alle Beispielmeldungen sind fiktiv. Der Schalter oben wechselt zu **Eigene Daten**. Unter **Datenquellen** kannst du Einträge anlegen, bearbeiten, löschen oder als CSV importieren. Die Anwendung ruft keine externen Portale oder CRM-Daten ab.
2. Jede Änderung aktualisiert atomar den **automatischen Monatsbericht** für alle betroffenen Monate. Wenn du den letzten Eintrag eines Monats entfernst, entfällt dessen automatischer Bericht. Du findest die Berichte unter **Berichte**.
3. In der **Übersicht** zeigen die Kurven sechs Monatswerte einschließlich des ausgewählten Monats. Die Veränderung ist die Differenz zur Anzahl der Einträge im Vormonat, nicht in Prozent. Fehlende Einträge zählen als null; unvollständige Monate werden nicht hochgerechnet. Die Karte **Verlorene Angebote** zeigt die angebotenen Leistungen und die dokumentierten Absagegründe. Fehlende Gründe bleiben ausdrücklich unbekannt.
4. **Bericht erstellen** speichert zusätzlich eine unveränderliche Kopie mit eigenem Titel und auswählbaren Datenquellen. Kopien bleiben auch nach dem Ändern oder Löschen von Einträgen erhalten, bis du sie separat löschst. Du kannst [Berichte](docs/bericht.png) drucken oder als Textdatei herunterladen.

Die regelbasierte Zusammenfassung zählt Meldungen, Screening-Ergebnisse, Angebote und deren Themen. Gewinnquote = gewonnen / (gewonnen + verloren); offene Angebote sind ausgenommen. Themen werden über identische Themenbezeichnungen zusammengeführt. Der Abgleich zeigt, wo verlorene Angebote und als relevant eingestufte Ausschreibungen im selben Monat dasselbe Thema haben. Er unterstellt keinen kausalen Zusammenhang. Eine KI oder externe Dienste sind nicht erforderlich.

## Import

Unter **Datenquellen → CSV importieren** erhältst du eine Vorlage mit fiktiven Beispielen. Ersetze die Beispielzeilen vor dem Import. UTF-8, Semikolon oder Komma, maximal 2.000 Zeilen mit Daten und 4 MiB pro Datei im Browser (5 MiB für die gesamte JSON-Anfrage). Alle acht Spalten müssen vorhanden sein:

```text
date;kind;title;source;topic;content;status;reason
2026-08-13;policy;Konsultation;Beispielbehörde;Netze;Entwurf zu Anschlussregeln;;
2026-08-15;tender;Netzplanung;Beispielstadt;Netze;Zielnetzplanung 2045;Relevant;
2026-08-21;offer;Lastprognose;Musterwerke;Netze;Lastmodell und drei Szenarien;Verloren;Preisabstand zum Bestbieter
```

- `date` ist das Zuordnungsdatum (`JJJJ-MM-TT`), `title` der Titel, `source` die Quelle bzw. der Auftraggeber, `topic` die Themenbezeichnung, `content` der Inhalt bzw. der angebotene Leistungsumfang. Alle fünf sind Pflichtfelder.
- `kind`: `policy` (Status leer), `tender` (`Relevant`, `Prüfen`, `Nicht relevant`) oder `offer` (`Gewonnen`, `Verloren`, `Offen`).
- `reason` ist optional und nur für `Verloren` zulässig.
- Identische Datensätze werden übersprungen. Abweichende Inhalte erzeugen neue Einträge; bestehende Angebote zur Statusänderung **bearbeiten**, nicht erneut importieren. Ungültige Zeilen verhindern den gesamten Import.

## Lokale API und Tests

Die Oberfläche verwendet `GET /api/overview?mode=own&month=2026-08`, `POST /api/entries` (JSON mit den Importfeldern), `PUT` bzw. `DELETE /api/entries/<id>`, `POST /api/import` (`{"csv":"…"}`), `POST /api/reports` (`{"mode":"own","month":"2026-08","kinds":["policy","tender","offer"]}`) und `GET` bzw. `DELETE /api/reports/<id>?mode=own`. Für die Demo `mode=demo` verwenden. Schreibzugriffe auf Einträge und Importe betreffen ausschließlich eigene Daten.

```bash
python -m unittest discover -s tests -v
```

Die Tests laufen mit temporären Datenbanken. Für das Frontend werden [Inter](static/LICENSE-Inter.txt) und [Lucide](static/LICENSE-Lucide.txt) lokal ausgeliefert.
