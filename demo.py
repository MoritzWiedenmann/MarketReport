"""Fiktive Beispieldaten für den Marktbericht, keine tatsächlichen Meldungen."""

from datetime import date, timedelta

NETZ = "Netzinfrastruktur"
WAERME = "Wärmewende"
EE = "Erneuerbare Energien"
SPEICHER = "Speicher & Flexibilität"
MOBIL = "Elektromobilität"
DIGITAL = "Digitalisierung"
H2 = "Wasserstoff"

# Vom laufenden Monat rückwärts: Meldungen, Ausschreibungen, gewonnene,
# verlorene und offene Angebote.
_MONTHS = (
    (12, 38, 11, 8, 5),
    (10, 32, 8, 9, 4),
    (14, 35, 12, 6, 5),
    (8, 24, 7, 7, 3),
    (11, 29, 9, 5, 6),
    (7, 21, 6, 6, 2),
)

_POLICY = (
    (NETZ, "Bundesnetzagentur", "Bundesnetzagentur konkretisiert Vorgaben für flexible Netzentgelte",
     "Der Entwurf sieht regionale Zeitfenster vor. Verteilnetzbetreiber sollen Preisstufen und Lastspitzen für jedes Netzgebiet ausweisen."),
    (WAERME, "Bundesrat", "Bundesrat fordert schnellere Genehmigungen für Wärmenetze",
     "Die Länder schlagen vor, Leitungsbau und Erzeugungsanlagen in einem gemeinsamen Verfahren zu prüfen."),
    (SPEICHER, "Bundesnetzagentur", "Neue Anschlussregeln für Batteriespeicher in Konsultation",
     "Für Speicher mit begrenzter Einspeisung sollen Betreiber die maximale Bezugs- und Einspeiseleistung getrennt vereinbaren können."),
    (EE, "Bundeswirtschaftsministerium", "Förderrahmen für Solaranlagen auf Gewerbedächern überarbeitet",
     "Der Vorschlag bündelt mehrere Dachflächen eines Gewerbeparks für die Förderanmeldung. Die Zählerkonzepte bleiben standortbezogen."),
    (DIGITAL, "Bundesamt für Sicherheit in der Informationstechnik", "Vereinfachter Gerätetausch bei intelligenten Messsystemen geplant",
     "Der technische Entwurf beschreibt, wie Messstellenbetreiber beim Wechsel des Gateways bestehende Tarifprofile übernehmen können."),
    (NETZ, "EU-Kommission", "EU-Kommission schlägt einheitliche Karten für Netzkapazitäten vor",
     "Freie Anschlussleistung und Wartezeiten sollen je Spannungsebene in einem maschinenlesbaren Format veröffentlicht werden."),
    (MOBIL, "Bundesverkehrsministerium", "Ladeförderung soll erstmals auch Betriebshöfe abdecken",
     "Der Förderentwurf berücksichtigt neben den Ladepunkten auch Transformatoren und Lastmanagement für elektrische Busflotten."),
    (H2, "Bundesnetzagentur", "Entwurf für Zugang zum Wasserstoffkernnetz vorgelegt",
     "Die Konsultation behandelt Reservierungsfristen für Industriekunden und die Rückgabe ungenutzter Transportkapazitäten."),
    (WAERME, "Bundesbauministerium", "Leitfaden zur Wärmeplanung kleiner Gemeinden aktualisiert",
     "Benachbarte Gemeinden sollen Verbrauchsdaten gemeinsam erheben und Potenziale für gemeindeübergreifende Wärmenetze prüfen."),
    (EE, "Umweltbundesamt", "Neue Kriterien für naturverträgliche Solarparks vorgeschlagen",
     "Projektentwickler sollen Pflegepläne und Mindestabstände für Wildtierkorridore bereits bei der Standortwahl berücksichtigen."),
    (SPEICHER, "EU-Parlament", "Ausschuss befürwortet lokale Flexibilitätsmärkte",
     "Verteilnetzbetreiber könnten verschiebbare Lasten künftig gebietsweise ausschreiben. Vorgesehen sind auch gebündelte Gebote kleiner Anbieter."),
    (NETZ, "Bundeswirtschaftsministerium", "Neue Berichtspflichten für den Verteilnetzausbau diskutiert",
     "Geplant ist ein jährlicher Soll-Ist-Vergleich für Investitionen, Baufortschritt und zusätzlich geschaffene Anschlussleistung."),
    (DIGITAL, "Bundesnetzagentur", "Konsultation zum Austausch von Viertelstundenwerten gestartet",
     "Marktpartner sollen fehlende Messwerte künftig nach einem gemeinsamen Verfahren kennzeichnen und nachliefern."),
    (WAERME, "Bundesamt für Wirtschaft und Ausfuhrkontrolle", "Anforderungen an Transformationspläne für Fernwärme präzisiert",
     "Die Entwurfsfassung verlangt eine getrennte Darstellung von Wärmequellen, Spitzenlast und saisonalem Speicherbedarf."),
    (EE, "Bundesrat", "Länder beraten über Flächen für Windenergie entlang von Verkehrswegen",
     "Die Vorlage sieht vor, vorbelastete Standorte an Autobahnen bei der regionalen Flächenbewertung gesondert zu erfassen."),
    (H2, "EU-Kommission", "Neue Nachweisregeln für erneuerbaren Wasserstoff vorgeschlagen",
     "Betreiber von Elektrolyseanlagen sollen Herkunft und zeitliche Zuordnung des Strombezugs je Produktionsstandort dokumentieren."),
    (MOBIL, "Bundesverkehrsministerium", "Roamingpreise an öffentlichen Ladesäulen im Fokus",
     "Ein Vorschlag sieht vor, zeitabhängige Zuschläge und Blockiergebühren bereits vor Ladebeginn getrennt anzuzeigen."),
    (NETZ, "Bundesnetzagentur", "Wartelisten für Netzanschlüsse sollen transparenter werden",
     "Der Entwurf sieht verbindliche Meilensteine für reservierte Leistung vor. Nicht genutzte Kapazitäten könnten früher neu vergeben werden."),
)

# Die Ortsnamen und Auftraggeber dienen ausschließlich der Demonstration.
_PLACES = (
    "Westhafen", "Hohenfeld", "Lindenbruch", "Nordwinkel", "Mühlbachau", "Sonnberg",
    "Falkenried", "Waldhain", "Auenfurt", "Eichenfels", "Riedheim", "Küstenau",
    "Steinwiesen", "Talbrück", "Elbental", "Südhöhe", "Birkengrund", "Wiesenstedt",
    "Havelrode", "Ostwald", "Feldbrunn", "Buchental", "Kirchenau", "Weidenfels",
)

# Screening-Ergebnis, Thema, Auftraggeber, Titel und Auszug aus der Leistungsbeschreibung.
_TENDERS = (
    ("Relevant", NETZ, "Stadtwerke", "Zielnetzplanung für das Verteilnetz {}",
     "Last- und Einspeiseszenarien bis 2045 modellieren und den Ausbau von zwölf Umspannwerken priorisieren."),
    ("Relevant", WAERME, "Stadt", "Wärmeatlas für {}",
     "Gebäudedaten und Verbrauchswerte zu einem straßenscharfen Wärmekataster zusammenführen und Eignungsgebiete abgrenzen."),
    ("Relevant", SPEICHER, "Energiepark", "Machbarkeitsstudie für Großspeicher in {}",
     "Drei Anschlussvarianten für einen 50-MW-Batteriespeicher technisch und wirtschaftlich bewerten."),
    ("Nicht relevant", DIGITAL, "Stadtwerke", "Beschaffung von Smart-Meter-Gateways für {}",
     "Lieferung von 8.000 Geräten inklusive Logistik, Ersatzteilbevorratung und fünfjähriger Gewährleistung."),
    ("Prüfen", EE, "Landkreis", "Potenzialanalyse für Windenergie im Landkreis {}",
     "Ausschlussflächen kartieren, Winddaten auswerten und die Ergebnisse in sechs Bürgerforen vorstellen."),
    ("Prüfen", NETZ, "Netzgesellschaft", "Planung einer 110-kV-Trasse bei {}",
     "Trassenvarianten zwischen zwei Umspannwerken vergleichen und die Unterlagen für das Raumordnungsverfahren erstellen."),
    ("Relevant", MOBIL, "Verkehrsbetriebe", "Ladeinfrastruktur für das Busdepot {}",
     "Ladezeiten aus Umlaufplänen ableiten und Netzanschluss sowie Ladepunkte für 65 E-Busse dimensionieren."),
    ("Prüfen", H2, "Industriepark", "Wasserstoffbedarf am Industriestandort {}",
     "Abnahmeprofile von neun Industriebetrieben erheben und mögliche Anbindungen an das Kernnetz vergleichen."),
    ("Relevant", WAERME, "Stadtwerke", "Dekarbonisierung des Fernwärmenetzes {}",
     "Ein Erzeugungsportfolio aus Großwärmepumpen, Solarthermie und Wärmespeichern für drei Ausbaustufen optimieren."),
    ("Relevant", EE, "Stadt", "Solarkataster für kommunale Gebäude in {}",
     "Dachstatik, Eigenverbrauch und Investitionsbedarf für 48 öffentliche Liegenschaften bewerten."),
    ("Relevant", NETZ, "Netzgesellschaft", "Netzverträglichkeit von Wärmepumpen in {}",
     "Den gleichzeitigen Betrieb elektrischer Heizungen simulieren und kritische Ortsnetzstationen identifizieren."),
    ("Prüfen", DIGITAL, "Regionalwerke", "Migration der Messdatenplattform in {}",
     "Datenmodell und Migrationsplan entwickeln und historische Messreihen unter laufendem Betrieb überführen."),
    ("Relevant", SPEICHER, "Stadtwerke", "Flexibilitätsvermarktung für Gewerbekunden in {}",
     "Verschiebbare Lasten erfassen, Erlöse simulieren und ein Vertragsmodell für teilnehmende Betriebe entwickeln."),
    ("Nicht relevant", NETZ, "Regionalwerke", "Kabeltiefbau im Versorgungsgebiet {}",
     "Sechs Kilometer Mittelspannungskabel verlegen und die Straßenoberflächen wiederherstellen."),
    ("Relevant", WAERME, "Klimaschutzagentur", "Abwärmenutzung im Gewerbegebiet {}",
     "Temperaturniveaus und saisonale Verfügbarkeit von Prozesswärme erheben und mit dem Quartiersbedarf abgleichen."),
    ("Relevant", MOBIL, "Stadt", "Standortkonzept für Schnelllader in {}",
     "Verkehrsströme und Netzkapazitäten auswerten und zwölf Flächen für eine Konzessionsvergabe auswählen."),
    ("Nicht relevant", EE, "Energiepark", "Direktvermarktung für den Solarpark {}",
     "Erzeugungsprognosen, Fahrplanmeldung und Bilanzkreisverantwortung für 32 MWp über drei Jahre übernehmen."),
    ("Prüfen", DIGITAL, "Netzgesellschaft", "Digitale Netzakte für {}",
     "Bestandspläne georeferenzieren, Datenlücken erfassen und eine Schnittstelle zum bestehenden GIS konzipieren."),
    ("Relevant", NETZ, "Stadtwerke", "Investitionsplanung für Ortsnetze in {}",
     "Sanierungsbedarf von 180 Stationen ermitteln und einen belastbaren Zehnjahresplan mit Kostenkorridoren erstellen."),
    ("Prüfen", H2, "Regionalwerke", "Umstellung des Gasverteilnetzes {} auf Wasserstoff",
     "Materialverträglichkeit der Leitungen prüfen und Umstellungsreihenfolge für vier Teilnetze festlegen."),
    ("Relevant", WAERME, "Wohnungsbaugesellschaft", "Quartiersversorgung in {} mit kalter Nahwärme",
     "Sondenfelder auslegen, Wärmepumpen vergleichen und ein Betreibermodell für 420 Wohnungen ausarbeiten."),
    ("Nicht relevant", SPEICHER, "Stadtwerke", "Betriebsführung für den Batteriespeicher {}",
     "Rund-um-die-Uhr-Überwachung, Störungsdienst und regelmäßige Wartung der Wechselrichter sicherstellen."),
    ("Prüfen", EE, "Landkreis", "Bürgerbeteiligung am Windpark {}",
     "Beteiligungsmodelle auf Wirtschaftlichkeit prüfen und einen Dialog mit den Anliegergemeinden organisieren."),
    ("Relevant", NETZ, "Netzgesellschaft", "Engpassprognosen für die Mittelspannung in {}",
     "Aus Einspeisedaten und Wetterprognosen eine tagesaktuelle Lastflussrechnung für 34 Abgänge aufbauen."),
    ("Relevant", DIGITAL, "Stadtwerke", "Rolloutplanung für intelligente Messsysteme in {}",
     "Einbaufälle segmentieren, Montagekapazitäten planen und die Kundenkommunikation für den Zählerwechsel vorbereiten."),
    ("Relevant", MOBIL, "Abfallwirtschaft", "Elektrifizierung der Entsorgungsflotte {}",
     "Tourendaten analysieren und einen Umstellungsfahrplan für 28 Sammelfahrzeuge samt Ladeinfrastruktur erstellen."),
    ("Nicht relevant", WAERME, "Stadtwerke", "Geothermische Erkundung im Stadtgebiet {}",
     "Seismische Messungen durchführen und die Ergebnisse für die Planung zweier Tiefenbohrungen auswerten."),
    ("Prüfen", H2, "Energiepark", "Standortprüfung für einen Elektrolyseur in {}",
     "Wasserbezug, Stromanschluss und Sauerstoffverwertung für eine Anlage mit 20 MW Eingangsleistung prüfen."),
    ("Relevant", NETZ, "Regionalwerke", "Standardisierung von Netzanschlussprozessen in {}",
     "Bearbeitungszeiten vom Antrag bis zur Inbetriebnahme auswerten und ein einheitliches Prüfverfahren entwickeln."),
    ("Relevant", EE, "Stadtwerke", "Strombezugsvertrag für den Windpark {}",
     "Preisstruktur und Mengenrisiken eines langfristigen Strombezugsvertrags bewerten und die Verhandlung begleiten."),
    ("Relevant", SPEICHER, "Industriepark", "Lastspitzenkappung am Standort {}",
     "Viertelstundenwerte für fünf Produktionslinien auswerten und Speichergrößen gegen reduzierte Netzentgelte rechnen."),
    ("Prüfen", WAERME, "Landkreis", "Sanierungsfahrplan für Schulgebäude in {}",
     "Verbrauchsdaten und Gebäudehüllen von 16 Schulen bewerten und die Umstellung der Heiztechnik priorisieren."),
    ("Relevant", DIGITAL, "Stadt", "Kommunales Energieportal für {}",
     "Öffentliche Verbrauchs- und Erzeugungsdaten zusammenführen und Kennzahlen für die Klimaberichterstattung bereitstellen."),
    ("Nicht relevant", NETZ, "Netzgesellschaft", "Schutzkonzept für das Umspannwerk {}",
     "Kurzschlussströme berechnen und Staffelzeiten der Schutzgeräte mit den nachgelagerten Netzen abstimmen."),
    ("Nicht relevant", MOBIL, "Stadtwerke", "Wartung öffentlicher Ladesäulen in {}",
     "Die elektrische Prüfung, Reinigung und Entstörung von 120 AC-Ladepunkten im Stadtgebiet übernehmen."),
    ("Relevant", EE, "Regionalwerke", "Repowering im Windvorranggebiet {}",
     "Ertrag und Genehmigungsrisiken für den Ersatz von zwölf Altanlagen durch fünf neue Turbinen bewerten."),
    ("Relevant", WAERME, "Stadtwerke", "Tarifmodell für Fernwärmekunden in {}",
     "Preisgleitklauseln überprüfen und die Verteilungswirkung alternativer Grund- und Arbeitspreise berechnen."),
    ("Prüfen", NETZ, "Stadt", "Begleitung der Stromkonzessionsvergabe in {}",
     "Netzdaten aufbereiten, technische Bewertungskriterien entwickeln und eingehende Betriebskonzepte vergleichen."),
)

# Der Grund pro Angebot wird nur im Fall einer Absage verwendet.
_OFFERS = (
    (WAERME, "Stadt", "Kommunale Wärmeplanung für {}",
     "Bestandsanalyse, Potenzialkarten für Abwärme und Geothermie sowie drei Workshops mit lokalen Versorgern.",
     "Das erfolgreiche Angebot lag bei vergleichbarem Leistungsumfang 12 % unter unserem Preis."),
    (NETZ, "Regionalwerke", "Ausbauplanung für das Mittelspannungsnetz {}",
     "Lastflussmodell für 90 Stationen, drei Szenarien für die Einspeisung und Investitionsplan bis 2040.",
     "Der Auftraggeber verlangte ein lauffähiges Netzmodell bereits vier Wochen nach Projektstart."),
    (EE, "Energiepark", "Stromliefermodell für den Solarpark {}",
     "Erzeugungsprognose, Preisband für einen zehnjährigen Liefervertrag und Bewertung des Ausfallrisikos.",
     "Der Zuschlag ging an einen Anbieter mit eigener Bilanzkreisführung."),
    (NETZ, "Stadtwerke", "Digitaler Zwilling für das Ortsnetz {}",
     "Zusammenführung von GIS- und Messdaten, Lastflussberechnung und Erprobung an 25 Ortsnetzstationen.",
     "Für die geforderte GIS-Schnittstelle fehlte eine Referenz aus dem laufenden Netzbetrieb."),
    (SPEICHER, "Industriepark", "Batteriespeicher für die Produktion in {}",
     "Speicherauslegung für zwei Fertigungslinien, Simulation der Lastspitzen und Wirtschaftlichkeitsvergleich.",
     "Der Kunde entschied sich für ein Komplettangebot einschließlich Lieferung und Montage."),
    (DIGITAL, "Netzgesellschaft", "Messstellenbetrieb in {} digitalisieren",
     "Prozessaufnahme, Konzeption der Geräteverwaltung und Begleitung der ersten 500 Zählerwechsel.",
     "Der Wettbewerber konnte ein bereits integriertes Werkzeug zur Geräteverwaltung bereitstellen."),
    (WAERME, "Stadtwerke", "Transformationsplan für das Wärmenetz {}",
     "Wärmeerzeugung und Netzverluste bilanzieren, Großwärmepumpen auslegen und den Förderantrag vorbereiten.",
     "Der früheste angebotene Starttermin lag sechs Wochen nach der internen Förderfrist."),
    (MOBIL, "Verkehrsbetriebe", "Lademanagement für den Fuhrpark {}",
     "Umlaufbasierte Ladeprofile, Leistungsgrenzen am Netzanschluss und Pilotbetrieb für 30 Fahrzeuge.",
     "Der Auftraggeber bevorzugte einen Anbieter mit direkter Anbindung an die vorhandene Leitstelle."),
    (NETZ, "Regionalwerke", "Netzentgeltprognose für {}",
     "Erlösobergrenzen modellieren, Absatzmengen prognostizieren und Varianten für zeitvariable Tarife vergleichen.",
     "Das Vergleichsangebot umfasste ohne Aufpreis zwei weitere jährliche Tarifaktualisierungen."),
    (EE, "Landkreis", "Windflächenanalyse für den Landkreis {}",
     "Flächenbewertung nach Abstand, Windangebot und Anschlusskosten mit einer Rangfolge für acht Standorte.",
     "Das ausgewählte Team konnte zusätzlich eigene Artenschutzgutachten vorlegen."),
    (H2, "Industriepark", "Wasserstoffversorgung für {}",
     "Bedarfsprognose für Prozesswärme, Transportkostenvergleich und Fahrplan zur Anbindung an das Kernnetz.",
     "Das Vorhaben wurde nach dem Rückzug des größten Abnehmers nicht vergeben."),
    (NETZ, "Stadtwerke", "Anschlussprüfung für neue Gewerbeflächen in {}",
     "Modellierung von fünf Lastprofilen, Prüfung der Spannungsqualität und Kostenvergleich zweier Einspeisepunkte.",
     "Die geforderte Vor-Ort-Messung war nur als kostenpflichtige Zusatzleistung enthalten."),
    (WAERME, "Wohnungsbaugesellschaft", "Wärmepumpenkonzept für das Quartier {}",
     "Heizlastberechnung für 18 Gebäude, Vergleich zentraler und dezentraler Versorgung und Kosten je Wohneinheit.",
     "Für die Ausführungsplanung war ein gemeinsames Angebot mit einem Installationsbetrieb gefordert."),
    (DIGITAL, "Regionalwerke", "Kundenportal für Netzanschlüsse in {}",
     "Nutzerinterviews, Entwurf des Antragsprozesses und Prototyp zur Statusverfolgung für Installationsbetriebe.",
     "Der Kunde wählte eine Erweiterung seiner bestehenden Portalsoftware statt einer Neuentwicklung."),
    (SPEICHER, "Stadtwerke", "Vermarktungskonzept für den Speicher {}",
     "Vergleich von Regelenergie und Intraday-Handel mit Alterungsmodell für eine Batterie mit 40 MWh Kapazität.",
     "Das Angebot enthielt keine vom Kunden gewünschte Mindestgarantie für die Vermarktungserlöse."),
    (NETZ, "Netzgesellschaft", "Steuerbare Verbraucher im Netzgebiet {}",
     "Prozessdesign für die Anmeldung von Wärmepumpen und Wallboxen, Steuerungstest und Schulung der Leitstelle.",
     "Die geforderten zwei Praxiseinsätze mit der vorhandenen Steuerbox wurden nicht nachgewiesen."),
    (EE, "Stadt", "Photovoltaik auf Schuldächern in {}",
     "Anlagenplanung für neun Dächer, Eigenverbrauchsprognose und Unterlagen für eine gebündelte Vergabe.",
     "Die Stadt hat das gesamte Planungspaket an ihren kommunalen Eigenbetrieb übertragen."),
    (MOBIL, "Landkreis", "Ladepunkte an Pendlerparkplätzen in {}",
     "Auslastungsprognose, Anschlussprüfung und Vergleich von Eigenbetrieb und Konzession für 15 Parkplätze.",
     "Das ausgewählte Konzept enthielt zusätzlich verbindliche Kostenangebote der Netzbetreiber."),
    (WAERME, "Regionalwerke", "Abwärme für die Fernwärmeversorgung {}",
     "Messkonzept für zwei industrielle Quellen, Auslegung einer Transportleitung und Bewertung der Wärmegestehungskosten.",
     "Der Mitbewerber bot die notwendigen Temperaturmessungen im Festpreis an."),
    (DIGITAL, "Stadtwerke", "Datenqualität im Energiedatenmanagement {}",
     "Prüfregeln für Messreihen, automatisierte Erkennung von Datenlücken und Konzept für die Ersatzwertbildung.",
     "Die Fachabteilung benötigte eine sofort einsetzbare Lösung statt eines vorgelagerten Konzepts."),
    (SPEICHER, "Netzgesellschaft", "Flexibilitätsplattform für das Netzgebiet {}",
     "Marktdesign, Teilnahmebedingungen und simulierte Gebote von Haushalten und Gewerbebetrieben in drei Netzbezirken.",
     "Den Ausschlag gab ein bestehendes Teilnehmernetzwerk des anderen Anbieters."),
    (NETZ, "Regionalwerke", "Netzstrategieberatung für {}",
     "Zustandsbewertung des Anlagenbestands, Ersatzinvestitionen nach Ausfallrisiko und Finanzierungsbedarf je Teilnetz.",
     "Die Bewertung der Transformatoren sollte auf eigenen Ölproben statt auf Bestandsdaten beruhen."),
    (EE, "Energiepark", "Ertragsgutachten für Freiflächenanlagen in {}",
     "Verschattungsanalyse, Simulation verschiedener Modulneigungen und Prognose der jährlichen Netzeinspeisung.",
     "Die finanzierende Bank verlangte eine zusätzliche Akkreditierung für das Ertragsgutachten."),
    (H2, "Stadtwerke", "Elektrolyse und Wärmenutzung in {}",
     "Betriebsoptimierung nach Strompreisen und Abnahmeprofilen sowie Bewertung der Abwärmeeinspeisung in das Stadtnetz.",
     "Die Stadtwerke haben die Studie nach einer Kürzung des Investitionsbudgets gestrichen."),
)


def _interleave(*groups):
    """Verteile unterschiedlich lange Listen gleichmäßig, bei Gleichstand in Eingabereihenfolge."""
    ranked = [(i / len(group), value) for group in groups for i, value in enumerate(group)]
    return [value for _, value in sorted(ranked, key=lambda pair: pair[0])]


def _record(kind, topic, source, title, content, status="", reason=""):
    return {"kind": kind, "topic": topic, "source": source, "title": title,
                "content": content, "status": status, "reason": reason}


def demo_records(today: date) -> list[dict]:
    """Sechs Monatsgruppen mit wechselnden Beispielen, neueste Einträge zuerst."""
    result = []
    end = today
    for month, (news, tenders, won, lost, pending) in enumerate(_MONTHS):
        policies = [_record("policy", *_POLICY[(i + month * 7) % len(_POLICY)]) for i in range(news)]
        calls = []
        for i in range(tenders):
            status, topic, source, title, content = _TENDERS[(i + month * 5) % len(_TENDERS)]
            place = _PLACES[(i + month * 2) % len(_PLACES)]
            calls.append(_record("tender", topic, f"{source} {place}", title.format(place), content, status))

        offers = []
        outcomes = _interleave(["Verloren"] * lost, ["Gewonnen"] * won, ["Offen"] * pending)
        for i, status in enumerate(outcomes):
            topic, source, title, content, reason = _OFFERS[(i + month * 7) % len(_OFFERS)]
            place = _PLACES[(i + month * 3 + 1) % len(_PLACES)]
            offers.append(_record("offer", topic, f"{source} {place}", title.format(place), content,
                                  status, reason if status == "Verloren" else ""))

        rows = [policies[0], calls[0], offers[0], *_interleave(policies[1:], calls[1:], offers[1:])]
        for i, row in enumerate(rows):
            row["date"] = (end - timedelta(days=i * end.day // len(rows))).isoformat()
        result.extend(rows)
        end = end.replace(day=1) - timedelta(days=1)
    return result
