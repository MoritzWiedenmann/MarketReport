"""Integration tests for the reporting API, using a fresh SQLite file per test."""

import tempfile
import unittest
from pathlib import Path

from main import create_app

OFFER = {
    "date": "2026-08-31",
    "kind": "offer",
    "title": "Netzstudie Nord",
    "source": "Vertrieb",
    "topic": "Netzausbau",
    "content": "Szenarien für Lastspitzen",
    "status": "Verloren",
    "reason": "Referenz fehlte",
}
HEADER = "date,kind,title,source,topic,content,status,reason\n"
TENDER = '2026-08-01,tender,Netzplanung,Portal,Netze,"Planung, Beratung",Prüfen,\n'


class ReportApiTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.config = {"TESTING": True, "DATABASE": str(Path(directory.name) / "test.db")}
        self.client = create_app(self.config).test_client()

    def success(self, response):
        self.assertTrue(200 <= response.status_code < 300, response.get_data(as_text=True))
        return response

    def overview(self, month="2026-08", mode="own"):
        response = self.client.get("/api/overview", query_string={"mode": mode, "month": month})
        return self.success(response).get_json()

    def report(self, report_id):
        return self.success(self.client.get(f"/api/reports/{report_id}?mode=own")).get_json()

    def test_automatic_report_follows_entry_across_months(self):
        self.success(self.client.post("/api/entries", json=OFFER))
        august = self.overview()
        self.assertEqual(len(august["history"]), 6)
        self.assertEqual(len(august["reports"]), 1)
        report = self.report(august["reports"][0]["id"])
        self.assertEqual(report["entries"][0]["content"], OFFER["content"])
        self.assertEqual(report["entries"][0]["reason"], OFFER["reason"])
        self.assertTrue(report["summary"].strip())
        url = f"/api/entries/{august['entries'][0]['id']}"
        updated = dict(OFFER, date="2026-09-01", status="Gewonnen", reason="")
        self.success(self.client.put(url, json=updated))
        self.assertEqual(self.overview()["entries"], [])
        september = self.overview("2026-09")
        self.assertEqual(len(september["reports"]), 1)
        moved = self.report(september["reports"][0]["id"])
        self.assertEqual(moved["entries"][0]["status"], "Gewonnen")
        self.assertFalse(moved["entries"][0].get("reason"))
        self.success(self.client.delete(url))
        self.assertEqual(self.overview("2026-09")["reports"], [])
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_manual_report_keeps_only_requested_sources_and_survives_restart(self):
        self.success(self.client.post("/api/entries", json=OFFER))
        policy = dict(OFFER, kind="policy", title="Gesetzesentwurf", status="", reason="")
        self.success(self.client.post("/api/entries", json=policy))
        self.success(self.client.post("/api/import", json={"csv": HEADER + TENDER}))
        request = {
            "mode": "own",
            "month": "2026-08",
            "title": "Angebotsrückblick",
            "kinds": ["offer", "policy"],
        }
        report_id = self.success(self.client.post("/api/reports", json=request)).get_json()["id"]
        overview = self.overview()
        self.assertEqual(len(overview["reports"]), 2)
        snapshot = self.report(report_id)
        self.assertEqual(snapshot["title"], request["title"])
        self.assertCountEqual([e["kind"] for e in snapshot["entries"]], request["kinds"])
        for entry in overview["entries"]:
            self.success(self.client.delete(f"/api/entries/{entry['id']}"))
        self.client = create_app(self.config).test_client()
        self.assertEqual(self.report(report_id)["entries"], snapshot["entries"])
        self.assertEqual(self.report(report_id)["summary"], snapshot["summary"])
        url = f"/api/reports/{report_id}?mode=own"
        self.success(self.client.delete(url))
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.overview()["reports"], [])

    def test_import_is_atomic_and_deduplicates_within_and_between_uploads(self):
        invalid = TENDER.replace("2026-08-01", "2026-02-29")
        response = self.client.post("/api/import", json={"csv": HEADER + TENDER + invalid})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.overview()["entries"], [])
        self.assertEqual(self.overview()["reports"], [])
        for rows in (TENDER * 2, TENDER):
            self.success(self.client.post("/api/import", json={"csv": HEADER + rows}))
        entries = self.overview()["entries"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["content"], "Planung, Beratung")
        self.assertEqual(entries[0]["status"], "Prüfen")

    def test_bad_entries_do_not_create_reports(self):
        for changes in (
            {"date": "2026-02-30"},
            {"kind": "other"},
            {"title": "   "},
            {"kind": "tender", "reason": ""},
            {"status": "Relevant", "reason": ""},
        ):
            with self.subTest(changes=changes):
                response = self.client.post("/api/entries", json={**OFFER, **changes})
                self.assertEqual(response.status_code, 400)
        self.assertEqual(self.overview()["entries"], [])
        self.assertEqual(self.overview()["reports"], [])

    def test_private_entries_do_not_appear_in_demo(self):
        self.assertEqual(self.overview()["entries"], [])
        demo = self.overview(mode="demo")["entries"]
        self.success(self.client.post("/api/entries", json=OFFER))
        self.assertEqual(self.overview(mode="demo")["entries"], demo)
        self.assertEqual(len(self.overview()["entries"]), 1)

    def test_invalid_month_and_unknown_modes_are_rejected(self):
        for query in ("mode=own&month=2026-13", "mode=invalid&month=2026-08"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get("/api/overview?" + query).status_code, 400)

    def test_report_compares_matching_topics_and_excludes_open_bids_from_win_rate(self):
        for status in ("Gewonnen", "Verloren", "Offen"):
            self.success(self.client.post("/api/entries", json=dict(OFFER, status=status, reason="")))
        tender = dict(OFFER, kind="tender", title="Neue Ausschreibung", status="Relevant", reason="")
        self.success(self.client.post("/api/entries", json=tender))
        summary = self.report(self.overview()["reports"][0]["id"])["summary"]
        self.assertIn("50%", summary)
        self.assertIn("relevanten Ausschreibungen vertreten: Netzausbau (1)", summary)
        self.assertNotIn("Referenz fehlte", summary)

    def test_year_boundary_and_semicolon_import(self):
        header = HEADER.replace(",", ";")
        row = '2025-12-31;policy;Novelle;Landtag;Wärme;"Text; mit Trennzeichen";;\n'
        self.success(self.client.post("/api/import", json={"csv": "\ufeff" + header + row}))
        january = self.overview("2026-01")
        self.assertEqual(january["entries"], [])
        self.assertEqual(january["history"][-2]["policy"], 1)
        self.assertEqual(january["history"][-2]["month"], "2025-12")
        self.assertEqual(self.overview("2025-12")["entries"][0]["content"], "Text; mit Trennzeichen")

    def test_demo_snapshots_are_separate_and_automatic_reports_protected(self):
        from datetime import date

        month = date.today().strftime("%Y-%m")
        result = self.success(self.client.post("/api/reports", json={"mode": "demo", "month": month}))
        report_id = result.get_json()["id"]
        self.assertEqual(self.client.get(f"/api/reports/{report_id}?mode=own").status_code, 404)
        self.assertEqual(self.overview()["reports"], [])
        self.success(self.client.post("/api/entries", json=OFFER))
        auto_id = self.overview()["reports"][0]["id"]
        self.assertEqual(self.client.delete(f"/api/reports/{auto_id}?mode=own").status_code, 400)
        self.assertEqual(self.client.get(f"/api/reports/{auto_id}?mode=demo").status_code, 404)
