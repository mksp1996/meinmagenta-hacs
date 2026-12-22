# Kundencenter-Recherche (22. Dezember 2026)

## Öffentlich belegbarer Stand

| Teilbereich | Erkenntnis | Stand der Integration |
|---|---|---|
| Kontoanmeldung | Telekom dokumentiert normalen Login und Mehr-Faktor-Authentifizierung im offiziellen Dienst. | Keine Drittanbieter-Anmeldung verifiziert; keine Eingabe von Telekom-Passwörtern in HA. |
| Vertragsübersicht | Offizieller Bereich: https://www.telekom.de/mein-magenta-kundencenter/vertraege | Kein verifizierter API-Abruf. |
| Vertragsdetails | Ein öffentlicher Community-Beitrag nennt den internen Pfad `/mein-magenta-kundencenter/api/oaw/contractdetails/<interne-id>`. Ein solcher Hinweis ist keine Schnittstellendokumentation. | Nicht implementiert; Authentifizierung, aktuelle Erreichbarkeit, Feldnamen und Datentypen unbekannt. |
| Rechnungen | Offizieller Bereich: https://www.telekom.de/mein-magenta-kundencenter/zahlungen | Keine verifizierte Rechnungs-API. |
| Datengeschenke | Keine öffentlich dokumentierte, verifizierte Konto-API gefunden. | Kein automatischer Abruf oder Buchung. |
| Mobilfunk-Datenvolumen | Telekom verweist auf Datapass. Beim öffentlichen Abruf von `/home` wurde auf die Informationsseite am selben Host umgeleitet. | Read-only-HTML-Auslese am richtigen Mobilfunkanschluss; auf echten Vertragsdaten ungetestet. |
| Datapass-WLAN-Anmeldung | Berichte beschreiben SMS-Einmal-Link plus PIN sowie Browser-Sitzung. | Browser-Protokoll nicht verifiziert; keine automatisierte SMS-Anmeldung implementiert. |

Die MagentaBusiness-Netzwerk- und CPaaS-APIs stellen keine in der öffentlichen Dokumentation belegte MeinMagenta-Konto-API dar. Interne Client-IDs, OAuth-Scopes, Refresh-Token-Verfahren oder API-Pfade werden nicht geraten.

## Sicherheitsgrenzen

- Der reguläre Nutzer-Login und MFA werden nicht umgangen.
- Credentials werden weder verlangt noch in GitHub noch in Diagnoseausgaben gespeichert.
- Keine Übermittlung von Vertragsdaten an Dritte und keine schreibenden Kontoaktionen.
- Für Datapass in v0.1.1: begrenzte HTTPS-Weiterleitungen am festen offiziellen Host; keine automatischen Weiterleitungen bei der Bridge. Bei HTTP 401/403/429 kein weiterer Kompatibilitätsabruf in demselben Aktualisierungszyklus.
- Kein Testkonto und keine autorisierte Testsitzung vorhanden. Deshalb **kein Live-Login-Test und keine produktive Detail-API-Implementierung**.

## Optionale lokale Strukturanalyse für künftige freiwillige Tests

Der lokale Helfer `tools/portal_schema.py` ist **kein Konto-Connector**. Er kann einen freiwillig am eigenen Rechner erstellten HAR ausschließlich offline nach GET-Antworten des bekannten Kundencenter-API-Präfixes durchsuchen. Ausgabe: erlaubte statische Pfadsegmente, HTTP-Status und abstrakte Typstruktur, *ohne* Datenwerte, Rohantworten, Token, Query-Parameter oder Header. Unbekannte Pfadsegmente und Feldnamen werden durch Platzhalter ersetzt. Anmelde-/Tokenpfade und Schreibanfragen werden verworfen. Ein HAR kann hochsensible private Daten enthalten; niemals hochladen, in ein Issue kopieren oder mit Dritten teilen. Falls ein freiwilliger Entwickler den Helfer nutzt, nur das überprüfte, redigierte Ergebnis an andere weitergeben.

```bash
python tools/portal_schema.py lokal-aufgezeichnet.har --out portal-schema.json
```

Der Hilfe-Report wird nicht automatisch übertragen und nicht von Home Assistant benötigt. Die echte Konto-Anbindung bleibt blockiert, bis ein zulässiger, dokumentierter oder ausdrücklich autorisierter und reproduzierbar getesteter Zugang vorliegt.

## Quellen

- [Telekom: Anmeldung in der MeinMagenta App, einschließlich MFA](https://www.telekom.de/hilfe/apps-dienste/mein-magenta-app/login)
- [Telekom: Kundencenter](https://www.telekom.de/hilfe/vertrag-rechnung/meine-telekom/kundencenter)
- [Telekom: Datenvolumen ansehen](https://www.telekom.de/hilfe/vertrag-rechnung/vertrag/meine-daten/datenvolumen-ansehen)
- [Community-Hinweis auf contractdetails](https://telekomhilft.telekom.de/conversations/festnetz-internet/die-vertr%C3%A4ge-konnten-nicht-geladen-werden-fehler-in-app-brower-nach-vertragsumstellung/67d024310f55d104a336a72c)
- [Telekom Datapass – öffentlich sichtbare Informationsseite](https://pass.telekom.de/home)
- [teltarif: Datapass-WLAN-Login, April 2026](https://www.teltarif.de/telekom-datenverbrauch-abfrage/news/102846.html)
- [Offizielles MagentaBusiness API Portal](https://developer.telekom.com/de/MagentaBusiness-API-Portal)
