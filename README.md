# MeinMagenta für Home Assistant

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mksp1996&repository=meinmagenta-hacs&category=integration)

**Version 0.1.1 · experimentell · Nur Lesezugriff**

Inoffizielle Home-Assistant-Integration zur Darstellung von Telekom-Daten. Keine Verbindung zu Deutsche Telekom AG; keine offizielle MeinMagenta-App.

> **Wichtig:** Der direkte Telekom-Kundencenter-Login ist nicht implementiert. Die Recherche hat zwar Hinweise auf interne Endpunkte ergeben, aber keine öffentlich dokumentierte oder verifizierte Anmelde- und Konto-API. Deshalb wird kein ungetesteter Login angeboten. Die eigene JSON-Bridge ist nur eine freiwillige, erweiterte Schnittstelle für Entwickler und keine reguläre Telekom-Anbindung. Datapass funktioniert nur unter den unten genannten Voraussetzungen und muss am realen Anschluss erprobt werden.

## Datenquellen

| Daten | Datapass direkt | Eigene JSON-Bridge |
| --- | --- | --- |
| Mobilfunk-Datenvolumen, Verbrauch, Restprozentsatz | Ja, bei erreichbarer unterstützter Datapass-Seite | Ja |
| Tarifname, verbleibende Zeit | Sofern im HTML vorhanden | Ja |
| Mehrere Verträge (Mobilfunk, Festnetz, TV) | Nein, nur die aktuelle SIM | Ja |
| Vertragskosten, Vertragsende, Kündigungsfrist | Nein | Ja |
| Letzte Rechnung, Zahlungsstatus, offener Betrag | Nein | Ja |
| Verfügbare Datengeschenke, Geschenk-Datenvolumen | Nein | Ja |
| Automatischer Login ins Kundencenter / SMS-Login | Noch nicht implementiert | Die eigene Bridge muss die Daten bereitstellen |
| Datengeschenke aktivieren, kostenpflichtige Buchungen, Vertragsänderungen | Nein | Nein |

Die JSON-Bridge ist ein Data-Provider-Vertrag, **kein fertiger Telekom-Connector**. Mit den fiktiven Beispieldaten lässt sich der vollständige Datenpfad demonstrieren; für echte Daten muss ein eigener vertrauenswürdiger Dienst die nachfolgend dokumentierte JSON-Antwort liefern.

## Installation über HACS

1. HACS in Home Assistant öffnen, rechts oben **⋮ → Benutzerdefinierte Repositories**.
2. Repository: `https://github.com/mksp1996/meinmagenta-hacs`; Kategorie **Integration**.
3. **MeinMagenta** herunterladen und Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen**; nach **MeinMagenta** suchen.
5. Datenquelle auswählen und konfigurieren.

Mindestens Home Assistant 2026.3 (konservativer Mindeststand für lokale Brand-Assets). Die endgültige Kompatibilität muss am laufenden HA-System bestätigt werden. Alternativ den Ordner `custom_components/meinmagenta` in das gleichnamige Verzeichnis deiner HA-Konfiguration kopieren.

### A. Datapass direkt

- Home Assistant muss über die betreffende Telekom-SIM zur Webseite `https://pass.telekom.de/home` gelangen, z. B. über einen LTE-Router.
- Die alte JSON-API wird lediglich als Kompatibilitäts-Fallback versucht, da sie Berichten zufolge seit 2026 nicht mehr verfügbar ist.
- Bei normalem Festnetz/WLAN funktioniert das direkte Abrufen ohne entsprechende Authentifizierung in der Regel nicht. Der SMS-Browser-Login (Telekom-Kurzwahl 7277) wird von dieser Version **noch nicht** unterstützt; eine Browser-Sitzung wird nicht automatisch in HA übertragen.
- Unterstützt begrenzte Datenpakete; Unlimited-Tarife oder geänderte HTML-Strukturen können nicht ausgelesen werden.
- Polling: standardmäßig alle 15 Minuten, einstellbar 5–1440 Minuten. Bei Fehlern werden vorhandene Sensoren als nicht verfügbar angezeigt.

### B. Erweiterte Option: eigene JSON-Bridge (kein Telekom-Login)

Die Bridge stellt eine HTTP(S)-GET-URL mit JSON im Schema v1 bereit. HA sendet keinen Telekom-Login. Ein optionales Bearer-Token für deine eigene Bridge ist nur über HTTPS zulässig. Keine URL mit eingebetteten Zugangsdaten, Query oder Fragment. HTTP ohne Token nur in einem vertrauenswürdigen LAN nutzen. Bei der Bridge werden Weiterleitungen aus Sicherheitsgründen nicht verfolgt. Datapass akzeptiert ausschließlich eine begrenzte Anzahl HTTPS-Weiterleitungen auf pass.telekom.de ohne Query, Zugangsdaten oder Fragment.

Synthetische Testdaten: [examples/account.sample.json](examples/account.sample.json). **Diese Daten sind vollständig erfunden**, keine echten Verträge oder Rechnungen.

Der lokale Helfer kann zum Testen der Schnittstelle die Beispieldaten bereitstellen:

```bash
python tools/serve_snapshot.py --file examples/account.sample.json
```

Der Server hört standardmäßig nur auf `127.0.0.1:8765`. Er enthält keinen Telekom-Login. Für Home Assistant auf einem anderen Gerät kann bewusst eine private LAN-IP über `--bind` angegeben werden; dann nur fiktive Testdaten verwenden oder den Zugang in einem vertrauenswürdigen privaten Netz streng absichern. Als Endpoint `http://<LAN-IP>:8765/account.json` eintragen. Für Produktivdaten einen geschützten HTTPS-Dienst verwenden.

Alle Daten liegen in `contracts`, jeder Vertrag hat eine stabile, anonymisierte `id` und ein frei wählbares `label`. Bei einem neuen Vertrag werden die verfügbaren Sensoren automatisch hinzugefügt; nicht mehr vorhandene Felder/Verträge werden nicht verfügbar. Fehlend/unbekannt = Feld weglassen oder `null`, niemals durch 0 ersetzen.

| Feld | Typ und Einheit |
| --- | --- |
| schema_version | Ganzzahl 1 |
| source_updated_at (auf Kontoebene) | ISO-8601 mit Zeitzone, optional |
| id | Eindeutiger stabiler Alias, 1–48 Zeichen A–Z, a–z, 0–9, _ oder -; keine Rufnummer |
| label | Anzeigename (ohne sensible Vertragsnummer) |
| kind, tariff, invoice_status | Freier kurzer Text, optional |
| monthly_price_eur, invoice_amount_eur, outstanding_eur | EUR als JSON-Zahl |
| contract_end, cancellation_deadline, invoice_date | ISO-Datum YYYY-MM-DD |
| total_gb, remaining_gb, available_gift_gb | Volumen in GiB (1 GiB = 1024³ Bytes; historische Telekom-Konvention „GB“) |
| remaining_seconds | Restlaufzeit in Sekunden, nicht negativ |
| available_gifts | Anzahl verfügbarer Datengeschenke |

Alle übrigen Felder pro Vertrag sind optional. Verbrauch und Restprozentsatz werden berechnet, wenn Gesamt- und Restvolumen verfügbar sind. Der Aktualisierungssensor unterscheidet den letzten erfolgreichen Abruf vom optionalen Quellzeitpunkt. Ein erfolgreicher Abruf garantiert nicht, dass die eigene Bridge neue Daten vom Telekom-Kundencenter geliefert hat.

## Beispiel-Dashboard

Nach der Einrichtung stehen die Sensoren unter den jeweiligen HA-Geräten zur Verfügung. Benutze z. B. eine Gauge-Karte für den Restprozentsatz und eine Entitäten-Karte für den Rechnungssensor, Vertragsende und Geschenke. Entitätsnamen werden von deiner HA-Instanz vergeben und können umbenannt werden.

## Datenschutz

- Keine Buchungs-, Zahlungs- oder Änderungsaktionen.
- Keine Telemetrie; das Projekt lädt keine persönlichen Daten auf GitHub.
- Die optionale Bridge-Anmeldung wird lokal in Home Assistant gespeichert (Konfigurationsdateien und Backups schützen).
- Keine Rohantworten, Token, Rufnummern, Kundennummern, Rechnungs-PDFs oder HAR-Dateien in öffentliche Issues hochladen.
- Keine explizite Speicherung von Kontodokumenten; HA Recorder kann Sensorwerte historisieren.
- Kein Umgehen von Zugangssperren, MFA oder CAPTCHA. Authentifizierung muss über einen zulässigen Weg erfolgen.

## Nächste Schritte zur echten Kundencenter-Anbindung

[Rechercheergebnisse und Grenzen der direkten Anbindung](docs/portal-research.md). Die direkte Anmeldung wird erst nach Verifizierung eines zulässigen Anmeldeverfahrens implementiert. Das Projekt fordert derzeit weder Telekom-Passwörter noch SMS-Codes noch Sitzungscookies an.


Für automatische Vertrags-, Rechnungs- und Geschenkabfragen benötigt das Projekt einen an einem echten Kundenkonto getesteten, zulässigen Provider. Dazu werden anonymisierte Beispiele der Datenstruktur (Feldnamen, Datentypen, keine Tokens, Cookies, Kontonummern, Rufnummern oder PDF-Dokumente) und ein Test der Anmeldung am eigenen Gerät benötigt. Anschließend kann die Bridge durch einen echten Lesedaten-Provider ergänzt werden.

## Entwicklung / Tests

```bash
python -m unittest discover -s tests -v
python -m compileall -q custom_components
```

Die Unit-Tests benutzen ausschließlich synthetische Daten. In v0.1.1 werden zusätzlich Weiterleitungen, Zugriffs-/Abrufsperren und die datensparsame Strukturanalyse getestet. Es sind noch keine End-to-End-Tests mit einem echten Telekom-Anschluss oder einer produktiven Home-Assistant-Installation durchgeführt worden.

Technische Referenzen:
- [Telekom: Datenvolumen ansehen](https://www.telekom.de/hilfe/vertrag-rechnung/vertrag/meine-daten/datenvolumen-ansehen)
- [Öffentlich dokumentierte Datapass HTML-Feldnamen (Community, September 2026)](https://www.reddit.com/r/Scriptable/comments/1wn9xwa/german_small_widget_for_telekom_mobile_data_usage/)
- [HACS Integrationsanforderungen](https://hacs.xyz/docs/publish/integration/)

Lizenz: MIT.
