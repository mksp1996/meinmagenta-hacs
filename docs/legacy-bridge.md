> Nur für bereits bestehende Bridge-Konfigurationen. Seit 0.1.2 kann diese Quelle nicht mehr neu eingerichtet werden. Sie hat nie einen Telekom-Login ausgeführt.

# Historische JSON-Bridge (bis Version 0.1.1)

Die Bridge stellt eine HTTP(S)-GET-URL mit JSON im Schema v1 bereit. HA sendet keinen Telekom-Login. Ein optionales Bearer-Token für deine eigene Bridge ist nur über HTTPS zulässig. Keine URL mit eingebetteten Zugangsdaten, Query oder Fragment. HTTP ohne Token nur in einem vertrauenswürdigen LAN nutzen. Bei der Bridge werden Weiterleitungen aus Sicherheitsgründen nicht verfolgt. Datapass akzeptiert ausschließlich eine begrenzte Anzahl HTTPS-Weiterleitungen auf pass.telekom.de ohne Query, Zugangsdaten oder Fragment.

Synthetische Testdaten: [examples/account.sample.json](../examples/account.sample.json). **Diese Daten sind vollständig erfunden**, keine echten Verträge oder Rechnungen.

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

