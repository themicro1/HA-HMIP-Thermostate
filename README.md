# HA HMIP Thermostate

Home-Assistant-Integration mit eigener Karte für Homematic-IP-Heizungsgruppen (CCU/OpenCCU). Sie zeigt pro Raum, welcher Sollwert nach dem Wochenprogramm der CCU gilt und **warum**. Spätere Stufen legen Abweichungen für Anwesenheit, Fenster, PV, Urlaub und Kühlen darüber.

**Stand: Stufe 2, Anzeige.** Die Integration rechnet und zeigt an. Geschrieben wird nur, wenn du den Bedienteil-Abgleich ausdrücklich einschaltest.

## Was sie kann

- Wochenprogramm aus der CCU lesen, Planwert und nächsten Wechsel bestimmen
- Grund pro Raum, auch wenn eine Gruppe auf manuell steht
- Anwesenheit: Absenkung bei Arbeit/Schule und wenn alle weg sind, feste Temperatur bei „weiter weg“, Vorheizen nach Verlassen der Arbeits- oder Schulzone
- Urlaub als feste Temperatur über einen Schalter
- Fenster aus anderen Quellen
- Manuelle Änderungen am Thermostat erkennen, mit wählbarem Ende, sowie Partymodus
- Temperaturanhebung, wenn das EMS „wärmer“ meldet: je Raum gar nicht, immer oder nur tagsüber
- Profile P2 (Arbeit/Schule) und P3 (alle weg) aus P1 berechnen
- Raumtemperatur, Feuchte und ungünstigster Taupunkt aus mehreren Fühlern
- Offset-Vorschlag für den Regelfühler (nur Anzeige)
- Abgleich von Bedienteilen (Thermostate außerhalb der Gruppe) in beide Richtungen: Sollwert, Modus und Boost, anfangs aus
- Karten für das ganze Haus und für einen Raum
- Deutsch und Englisch

Absenkung, Anhebung und Übersteuerung werden vorerst nur berechnet und angezeigt. Zonen, Werte und Uhrzeiten stehen unter **Konfigurieren**, Abweichungen je Raum unter „Raum ändern“.

## Aktionen

`set_override`, `clear_override`, `start_party` und `stop_party`, jeweils mit dem Gerät des Raums.

## Voraussetzungen

- Home Assistant 2026.10 oder neuer
- [Homematic(IP) Local for OpenCCU](https://github.com/sukramj/homematicip_local) für das Wochenprogramm. Andere Thermostate funktionieren auch, dann ohne Plan.

## Installation

1. Vorher ein Backup von Home Assistant machen.
2. Im Marketplace (früher HACS) als eigenes Repository hinzufügen und herunterladen, oder den Ordner `custom_components/ha_hmip_thermostate` nach `/config/custom_components/` kopieren.
3. Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen → HA HMIP Thermostate.** Personen ankreuzen, Heizungsgruppen auswählen. Jede Gruppe wird ein Raum, Name, Regelfühler und Bedienteile werden automatisch zugeordnet.
5. Die Zuordnung je Raum über „Raum ändern“ prüfen, Fühler und Personen ergänzen.
6. Karte auf ein Dashboard legen:

```yaml
type: custom:hmip-thermostate-card
```

Optional: `title: Mein Titel`. Wird die Karte nicht gefunden, den Browser-Cache leeren.

### Karte für einen Raum

Zeigt alles zu einem Raum. Beim Hinzufügen einer Karte „HA HMIP Thermostate: Raum“ wählen und den Bereich einstellen, oder in YAML:

```yaml
type: custom:hmip-thermostate-room-card
area: e_esszimmer
```

| Option | Bedeutung |
|---|---|
| `area` | Bereich. Bei einem offenen Raum passt jeder seiner Bereiche. |
| `compact: true` | Zeigt nur eine Kachel, die Einzelheiten erscheinen beim Antippen. |
| `room` | Statt `area`: Name oder Kürzel des Raums, falls ein Bereich mehrere Räume hat. |

## Schalter

| Schalter | Anfangs | Bedeutung |
|---|---|---|
| Aktiv | ein | Hauptschalter |
| Nur anzeigen | ein | Es wird nichts geschrieben |
| Urlaub | aus | Alle Räume bekommen die Urlaubstemperatur |
| Automatik (je Raum) | ein | Der Raum macht mit |
| Abwesenheit berücksichtigen (je Raum) | ein | Aus: Der Raum wird bei Abwesenheit nicht abgesenkt. Eine einzelne Absenkung schaltest du mit 0 K ab. |
| Bedienteil-Abgleich (je Raum) | aus | Sollwert, Modus und Boost zwischen Gruppe und Bedienteilen angleichen |

Der Abgleich schreibt nur, wenn „Nur anzeigen“ aus ist und Aktiv, Automatik und Bedienteil-Abgleich ein sind. Vorher eine eigene Automation mit derselben Aufgabe deaktivieren, sonst schreiben beide.

## Übersetzungen

Texte der Oberfläche liegen in `translations/<sprache>.json`, Texte der Karte oben in `www/hmip-thermostate-card.js`. Für eine neue Sprache beide ergänzen. Fehlende Texte erscheinen auf Englisch.

## Entwicklung

```
pip install -r requirements_test.txt
python -m pytest tests
```

Die Rechenkette liegt ohne Home-Assistant-Abhängigkeit in `core/`.
