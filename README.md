# MeinMagenta für Home Assistant

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mksp1996&repository=meinmagenta-hacs&category=integration)

**Version 0.2.0 · experimentell · Nur Lesezugriff**

Inoffizielle Home-Assistant-Integration zur Darstellung von Telekom-Daten. Keine Verbindung zu Deutsche Telekom AG; keine offizielle MeinMagenta-App.

> **Wichtig:** Der direkte Telekom-Kundencenter-Login ist nicht implementiert. Die Recherche hat zwar Hinweise auf interne Endpunkte ergeben, aber keine öffentlich dokumentierte oder verifizierte Anmelde- und Konto-API. Deshalb wird kein ungetesteter Login angeboten. Die Einrichtung bietet Festnetz über lokale Router-Entitäten und Mobilfunk über Datapass. Keine JSON-Bridge, URL oder Telekom-Zugangsdaten erforderlich. Datapass funktioniert nur unter den unten genannten Voraussetzungen und muss am realen Anschluss erprobt werden.

## Festnetz ohne Bridge (neu ab 0.2.0)

- Technische Routerwerte über bereits vorhandene Home-Assistant-Entitäten, z. B. [FRITZ!Box Tools](https://www.home-assistant.io/integrations/fritz/). Keine zusätzlichen Router-Zugangsdaten in MeinMagenta erforderlich.
- Optional: Internet-Verbindungsstatus, Download-/Uploadrate, herunter- und hochgeladene Datenmengen, optische RX-/TX-Leistung, Latenz und Telefonie-Registrierung. Verfügbar nur, wenn der Router bzw. die vorhandene Integration diese Werte liefert. Einheit und Aktualisierung stammen vom gewählten Quellsensor; die Integration erfindet keine Messwerte.
- Störung melden und Status prüfen: Schaltflächen erzeugen lokale Benachrichtigungen mit Links zur offiziellen Telekom-Leitungsdiagnose bzw. Störungsübersicht. **Eine Störungsmeldung wird erst auf der Webseite durch dich erstellt; keine automatische Übermittlung.** Die lokale Verbindungsanzeige ist kein Nachweis einer Netzstörung bei der Telekom.
- Verträge/Rechnungen öffnen: Links ins offizielle Kundencenter. **Keine automatische Abfrage von Tarif, Kosten, Laufzeit oder Rechnungen.**

### Festnetz einrichten

1. Falls nicht bereits vorhanden, die passende Router-Integration (z. B. FRITZ!Box Tools) unter Einstellungen → Geräte & Dienste hinzufügen und die benötigten Sensoren aktivieren.
2. MeinMagenta hinzufügen und **Festnetz / Router-Sensoren** auswählen.
3. Die vorhandenen Sensoren einzeln zuordnen. Nur passende Quellsensoren wählen; Downloadrate ist kein Speedtest, wenn die Quelle die Leitungssynchronisation meldet. Bei Internet/Telefonie ist EIN = verbunden/registriert. Wenn keine passenden Entitäten vorhanden sind, kannst du die Felder leer lassen und trotzdem die Service-Links verwenden.
4. Anschließend die Sensoren und Schaltflächen des Geräts in deinem Dashboard verwenden. Daten erscheinen, sobald die ursprüngliche Quelle verfügbar ist. Unbekannte Quellen bleiben nicht verfügbar statt fälschlich 0/offline zu zeigen.

[Beispiel für ein Dashboard mit direkten Telekom-Service-Links](examples/festnetz-dashboard.yaml). Eine Festnetz- und eine Mobilfunk-Konfiguration können parallel existieren.

## Mobilfunk-Direktzugriff ohne Bridge

| Daten | Datapass direkt |
| --- | --- |
| Mobilfunk-Datenvolumen und Restprozentsatz | Bei erreichbarer unterstützter Datapass-Seite |
| Tarifname, verbleibende Zeit | Sofern im HTML vorhanden |
| Mehrere Verträge, Rechnungen, Kosten, Laufzeiten und Datengeschenke | Nicht verfügbar |
| Automatischer Login ins Kundencenter / SMS-WLAN-Login | Nicht implementiert |

## Installation über HACS

1. HACS in Home Assistant öffnen, rechts oben **⋮ → Benutzerdefinierte Repositories**.
2. Repository: `https://github.com/mksp1996/meinmagenta-hacs`; Kategorie **Integration**.
3. **MeinMagenta** herunterladen und Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen**; nach **MeinMagenta** suchen.
5. Anschlussart wählen. Bei Festnetz die vorhandenen Router-Entitäten zuordnen, bei Mobilfunk Name und Intervall eingeben. Kein JSON-Endpunkt, Token oder Telekom-Passwort nötig.

Mindestens Home Assistant 2026.3 (konservativer Mindeststand für lokale Brand-Assets). Die endgültige Kompatibilität muss am laufenden HA-System bestätigt werden. Alternativ den Ordner `custom_components/meinmagenta` in das gleichnamige Verzeichnis deiner HA-Konfiguration kopieren.

### Datapass direkt

- Home Assistant muss über die betreffende Telekom-SIM zur Webseite `https://pass.telekom.de/home` gelangen, z. B. über einen LTE-Router.
- Die alte JSON-API wird lediglich als Kompatibilitäts-Fallback versucht, da sie Berichten zufolge seit 2026 nicht mehr verfügbar ist.
- Bei normalem Festnetz/WLAN funktioniert das direkte Abrufen ohne entsprechende Authentifizierung in der Regel nicht. Der SMS-Browser-Login (Telekom-Kurzwahl 7277) wird von dieser Version **noch nicht** unterstützt; eine Browser-Sitzung wird nicht automatisch in HA übertragen.
- Unterstützt begrenzte Datenpakete; Unlimited-Tarife oder geänderte HTML-Strukturen können nicht ausgelesen werden.
- Polling: standardmäßig alle 15 Minuten, einstellbar 5–1440 Minuten. Bei Fehlern werden vorhandene Sensoren als nicht verfügbar angezeigt.

## Bestehende Installationen

Ab Version 0.1.2 wird die JSON-Bridge nicht mehr in der Einrichtung angeboten. Vorhandene funktionierende Bridge-Einträge werden aus Gründen der Abwärtskompatibilität nicht automatisch gelöscht. Für eine Einrichtung ohne Bridge die alte Konfiguration entfernen (falls bereits eingerichtet) und die Integration neu hinzufügen. [Historische Dokumentation](docs/legacy-bridge.md).

## Beispiel-Dashboard

Nach der Einrichtung stehen die Sensoren unter den jeweiligen HA-Geräten zur Verfügung. Benutze z. B. eine Gauge-Karte für den Restprozentsatz und eine Entitäten-Karte für das Restvolumen, den Verbrauch und den Tarif. Entitätsnamen werden von deiner HA-Instanz vergeben und können umbenannt werden.

## Datenschutz

- Keine Buchungs-, Zahlungs- oder Änderungsaktionen.
- Keine Telemetrie; das Projekt lädt keine persönlichen Daten auf GitHub.
- Die neue Datapass-Einrichtung speichert keine Zugangsdaten. Historische Bridge-Einträge können einen lokal gespeicherten Bridge-Token enthalten (Konfigurationsdateien und Backups schützen).
- Keine Rohantworten, Token, Rufnummern, Kundennummern, Rechnungs-PDFs oder HAR-Dateien in öffentliche Issues hochladen.
- Keine explizite Speicherung von Kontodokumenten; HA Recorder kann Sensorwerte historisieren.
- Kein Umgehen von Zugangssperren, MFA oder CAPTCHA. Authentifizierung muss über einen zulässigen Weg erfolgen.

## Nächste Schritte zur echten Kundencenter-Anbindung

[Rechercheergebnisse und Grenzen der direkten Anbindung](docs/portal-research.md). Die direkte Anmeldung wird erst nach Verifizierung eines zulässigen Anmeldeverfahrens implementiert. Das Projekt fordert derzeit weder Telekom-Passwörter noch SMS-Codes noch Sitzungscookies an.


Für automatische Vertrags-, Rechnungs- und Geschenkabfragen benötigt das Projekt einen an einem echten Kundenkonto getesteten, zulässigen Provider. Dazu werden anonymisierte Beispiele der Datenstruktur (Feldnamen, Datentypen, keine Tokens, Cookies, Kontonummern, Rufnummern oder PDF-Dokumente) und ein Test der Anmeldung am eigenen Gerät benötigt. Anschließend kann eine echte direkte Konto-Anbindung aufgebaut werden.

## Entwicklung / Tests

```bash
python -m unittest discover -s tests -v
python -m compileall -q custom_components
```

Die Unit-Tests benutzen ausschließlich synthetische Daten. Getestet werden Datenparser, Sicherheitsgrenzen, Konfigurationsschema und die Interpretation lokaler Sensorwerte. Es sind noch keine End-to-End-Tests mit einem echten Telekom-Anschluss oder einer produktiven Home-Assistant-Installation durchgeführt worden.

Technische Referenzen:
- [Telekom: Datenvolumen ansehen](https://www.telekom.de/hilfe/vertrag-rechnung/vertrag/meine-daten/datenvolumen-ansehen)
- [Öffentlich dokumentierte Datapass HTML-Feldnamen (Community, September 2026)](https://www.reddit.com/r/Scriptable/comments/1wn9xwa/german_small_widget_for_telekom_mobile_data_usage/)
- [HACS Integrationsanforderungen](https://hacs.xyz/docs/publish/integration/)

Lizenz: MIT.
