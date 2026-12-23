"""MarktRadar – lokales Marktmonitoring und automatische Monatsberichte."""

import csv
import io
import json
import os
import re
import sqlite3
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path

from flask import Flask, abort, current_app, g, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException

from demo import demo_records

MONTHS = [
    "Januar",
    "Februar",
    "März",
    "April",
    "Mai",
    "Juni",
    "Juli",
    "August",
    "September",
    "Oktober",
    "November",
    "Dezember",
]
STATUSES = {
    "policy": ("",),
    "tender": ("Relevant", "Prüfen", "Nicht relevant"),
    "offer": ("Gewonnen", "Verloren", "Offen"),
}
LIMITS = {
    "date": 10,
    "kind": 10,
    "title": 180,
    "source": 150,
    "topic": 100,
    "content": 5000,
    "status": 20,
    "reason": 1000,
}
SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, source TEXT NOT NULL,
    topic TEXT NOT NULL, content TEXT NOT NULL, status TEXT NOT NULL, reason TEXT NOT NULL,
    UNIQUE(date, kind, title, source, topic, content, status, reason)
);
CREATE INDEX IF NOT EXISTS by_date ON entries(date);
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mode TEXT NOT NULL, month TEXT NOT NULL, title TEXT NOT NULL,
    automatic INTEGER NOT NULL, updated TEXT NOT NULL, body TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS auto_month ON reports(month) WHERE automatic=1;
"""


def db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def params(data):
    mode, month = data.get("mode"), data.get("month")
    if mode not in ("own", "demo"):
        abort(400, "Ungültiger Datenbereich.")
    if not isinstance(month, str) or not re.fullmatch(r"[1-9][0-9]{3}-(0[1-9]|1[0-2])", month):
        abort(400, "Monat im Format JJJJ-MM angeben.")
    return mode, month


def payload():
    obj = request.get_json(silent=True)
    if not isinstance(obj, dict):
        abort(400, "Ein JSON-Objekt ist erforderlich.")
    return obj


def validate(item, prefix=""):
    def invalid(message):
        abort(400, prefix + message)

    if set(item) - set(LIMITS):
        invalid("Unbekannte Felder im Datensatz.")
    record = {}
    for key, limit in LIMITS.items():
        value = item.get(key, "")
        if not isinstance(value, str) or len(value.strip()) > limit or "\x00" in value:
            invalid(f"Feld „{key}“: Text mit maximal {limit} Zeichen erwartet.")
        record[key] = value.strip()
        if not record[key] and key not in ("status", "reason"):
            invalid(f"Pflichtfeld „{key}“ fehlt.")
    try:
        if date.fromisoformat(record["date"]).isoformat() != record["date"]:
            raise ValueError
    except ValueError:
        invalid("Ungültiges Datum. Erwartet: JJJJ-MM-TT.")
    if record["date"][0] == "0":
        invalid("Jahr muss mindestens 1000 sein.")
    if record["kind"] not in STATUSES:
        invalid("Typ muss policy, tender oder offer sein.")
    if record["status"] not in STATUSES[record["kind"]]:
        invalid("Status passt nicht zum Datentyp.")
    if record["reason"] and record["status"] != "Verloren":
        invalid("Absagegründe nur bei verlorenen Angeboten erfassen.")
    return record


def parse_csv(text):
    if not isinstance(text, str) or not text.strip():
        abort(400, "Keine CSV-Daten erhalten.")
    stream = io.StringIO(text.lstrip("\ufeff"), newline="")
    delimiter = ";" if ";" in stream.readline() else ","
    stream.seek(0)
    reader = csv.DictReader(stream, delimiter=delimiter, strict=True)
    try:
        fields = reader.fieldnames or []
        if set(fields) != set(LIMITS) or len(fields) != len(LIMITS):
            abort(400, "Bitte diese Spalten verwenden: " + ", ".join(LIMITS))
        rows = []
        for row in reader:
            if len(rows) >= 2000:
                abort(400, "Maximal 2.000 Einträge pro Import.")
            rows.append(validate(row, f"Zeile {reader.line_num}: "))
    except csv.Error:
        abort(400, f"Ungültiges CSV-Format bei Zeile {reader.line_num}.")
    if not rows:
        abort(400, "Die Datei enthält keine Einträge.")
    return rows


def entries(mode, start, end):
    if mode == "demo":
        rows = [r for r in demo_records(date.today()) if start <= r["date"][:7] <= end]
        return sorted(rows, key=lambda r: r["date"], reverse=True)
    rows = db().execute(
        "SELECT * FROM entries WHERE date BETWEEN ? AND ? ORDER BY date DESC, id DESC",
        (start + "-01", end + "-31"),
    )
    return [dict(row) for row in rows]


def last_months(month):
    year, number = map(int, month.split("-"))
    for offset in range(5, -1, -1):
        y, m = divmod(year * 12 + number - 1 - offset, 12)
        yield f"{y:04}-{m + 1:02}"


def history(rows, month):
    trend = []
    for key in last_months(month):
        selection = [row for row in rows if row["date"].startswith(key)]
        counts = Counter(r["kind"] for r in selection)
        trend.append(
            dict(
                month=key,
                lost=sum(r["status"] == "Verloren" for r in selection),
                **{kind: counts[kind] for kind in STATUSES},
            )
        )
    return trend


def month_label(month):
    return f"{MONTHS[int(month[5:]) - 1]} {month[:4]}"


def analyze(rows, kinds):
    """Deterministic synthesis; reasons are never inferred from the bid content."""
    counts = Counter(r["kind"] for r in rows)
    status = Counter(r["status"] for r in rows)
    topics = Counter(r["topic"] for r in rows)
    losses = Counter(r["topic"] for r in rows if r["status"] == "Verloren")
    lines = []
    if "policy" in kinds:
        lines.append(f"Politik und Regulierung: {counts['policy']} Meldungen.")
    if "tender" in kinds:
        lines.append(
            f"Ausschreibungen: {status['Relevant']} relevant, "
            f"{status['Prüfen']} noch zu prüfen und {status['Nicht relevant']} nicht relevant."
        )
    if "offer" in kinds:
        decided = status["Gewonnen"] + status["Verloren"]
        lines.append(
            f"Angebote: {status['Gewonnen']} gewonnen, {status['Verloren']} verloren, "
            f"{status['Offen']} offen."
        )
        if decided:
            lines.append(f"Gewinnquote bei entschiedenen Angeboten: {status['Gewonnen'] / decided:.0%}.")
    lines.append("Häufigste Themen: " + ", ".join(f"{t} ({n})" for t, n in topics.most_common(3)) + ".")
    if losses:
        lines.append(
            "Häufigste Themen verlorener Angebote: "
            + ", ".join(f"{t} ({n})" for t, n in losses.most_common(3))
            + "."
        )
        relevant = Counter(r["topic"] for r in rows if r["status"] == "Relevant")
        overlap = [topic for topic, _ in relevant.most_common() if topic in losses]
        if overlap:
            lines.append(
                "Auch bei relevanten Ausschreibungen vertreten: "
                + ", ".join(f"{topic} ({relevant[topic]})" for topic in overlap[:3])
                + "."
            )
    return "\n".join(lines)


def save_report(mode, month, title, kinds, rows, automatic=False):
    conn = db()
    if not rows:
        if automatic:
            conn.execute("DELETE FROM reports WHERE automatic=1 AND month=?", (month,))
            return
        abort(400, "Keine Daten für diese Auswahl vorhanden.")
    body = {"kinds": kinds, "entries": rows, "summary": analyze(rows, kinds)}
    now = datetime.now(UTC).isoformat()
    result = conn.execute(
        """
        INSERT INTO reports(mode, month, title, automatic, updated, body) VALUES(?,?,?,?,?,?)
        ON CONFLICT(month) WHERE automatic=1 DO UPDATE SET updated=excluded.updated, body=excluded.body
        RETURNING id""",
        (mode, month, title, automatic, now, json.dumps(body, ensure_ascii=False)),
    )
    return result.fetchone()["id"]


def refresh(months):
    for month in months:
        save_report(
            "own",
            month,
            "Marktbericht " + month_label(month),
            list(STATUSES),
            entries("own", month, month),
            automatic=True,
        )


def insert(records):
    months = set()
    added = 0
    with db() as conn:
        for record in records:
            cursor = conn.execute(
                """INSERT INTO entries(date,kind,title,source,topic,content,status,reason)
                VALUES(:date,:kind,:title,:source,:topic,:content,:status,:reason) ON CONFLICT DO NOTHING""",
                record,
            )
            if cursor.rowcount:
                added += 1
                months.add(record["date"][:7])
        refresh(months)
    return jsonify(added=added, skipped=len(records) - added, month=max(r["date"][:7] for r in records))


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        DATABASE=os.environ.get("MARKET_DB", str(Path(app.instance_path) / "markt.sqlite3")),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
    )
    if config:
        app.config.update(config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)

    @app.teardown_appcontext
    def close_db(error):
        if "db" in g:
            g.db.close()

    with app.app_context():
        db().executescript(SCHEMA)

    @app.after_request
    def headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(HTTPException)
    def error(exc):
        message = "Die Anfrage ist zu groß (max. 5 MiB)." if exc.code == 413 else exc.description
        return jsonify(error=message), exc.code

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/overview")
    def overview():
        mode, month = params(request.args)
        start = next(last_months(month))
        rows = entries(mode, start, month)
        reports = db().execute(
            """SELECT id,title,month,updated,automatic FROM reports
                                   WHERE mode=? ORDER BY updated DESC""",
            (mode,),
        )
        return jsonify(
            entries=[r for r in rows if r["date"].startswith(month)],
            history=history(rows, month),
            reports=[dict(r) for r in reports],
            today=date.today().isoformat(),
        )

    @app.post("/api/entries")
    def add_entry():
        return insert([validate(payload())])

    @app.post("/api/import")
    def import_entries():
        return insert(parse_csv(payload().get("csv")))

    @app.route("/api/entries/<int:entry_id>", methods=["PUT", "DELETE"])
    def change_entry(entry_id):
        with db() as conn:
            conn.execute("BEGIN IMMEDIATE")
            previous = conn.execute("SELECT date FROM entries WHERE id=?", (entry_id,)).fetchone()
            if not previous:
                abort(404, "Eintrag nicht gefunden.")
            months = {previous["date"][:7]}
            if request.method == "DELETE":
                conn.execute("DELETE FROM entries WHERE id=?", (entry_id,))
            else:
                record = validate(payload())
                try:
                    conn.execute(
                        """UPDATE entries SET date=:date,kind=:kind,title=:title,source=:source,
                                 topic=:topic,content=:content,status=:status,reason=:reason WHERE id=:id""",
                        dict(record, id=entry_id),
                    )
                except sqlite3.IntegrityError:
                    abort(400, "Ein identischer Eintrag ist bereits vorhanden.")
                months.add(record["date"][:7])
            refresh(months)
        return jsonify(ok=True)

    @app.post("/api/reports")
    def generate():
        data = payload()
        mode, month = params(data)
        kinds = data.get("kinds", list(STATUSES))
        if not isinstance(kinds, list) or not kinds or any(k not in tuple(STATUSES) for k in kinds):
            abort(400, "Bitte gültige Datenquellen auswählen.")
        title = data.get("title", "Marktbericht " + month_label(month))
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 180:
            abort(400, "Titel mit 1–180 Zeichen eingeben.")
        with db():
            rows = [r for r in entries(mode, month, month) if r["kind"] in kinds]
            report_id = save_report(mode, month, title.strip(), kinds, rows)
        return jsonify(id=report_id), 201

    @app.route("/api/reports/<int:report_id>", methods=["GET", "DELETE"])
    def report(report_id):
        with db() as conn:
            row = conn.execute(
                "SELECT * FROM reports WHERE id=? AND mode=?", (report_id, request.args.get("mode"))
            ).fetchone()
            if not row:
                abort(404, "Bericht nicht gefunden.")
            if request.method == "DELETE":
                if row["automatic"]:
                    abort(400, "Automatische Berichte sind an die Quelldaten gebunden.")
                conn.execute("DELETE FROM reports WHERE id=?", (report_id,))
                return jsonify(ok=True)
            data = dict(row)
            data.update(json.loads(data.pop("body")))
            return jsonify(data)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")))
