<p align="center"><a href="README.md"><img src="docs/images/flags/de.svg" height="14" alt=""> Deutsch</a> · <a href="README.en.md"><img src="docs/images/flags/gb.svg" height="14" alt=""> English</a> · <a href="README.fr.md"><img src="docs/images/flags/fr.svg" height="14" alt=""> Français</a></p>

<p align="center"><img src="custom_components/ha_hmip_thermostate/brand/icon.png" width="96" alt=""></p>

<h1 align="center">HA HMIP Thermostate</h1>

<p align="center"><b>Die Heizung folgt dem Wochenprogramm der CCU, passt sich dem Alltag an und sagt, warum.</b></p>

<p align="center">
<a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-HMIP-Thermostate&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Im Marketplace (HACS) öffnen"></a>
</p>

<p align="center">
<img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom">
<img src="https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5.svg" alt="Home Assistant 2026.10+">
<img src="https://img.shields.io/badge/Sprachen-DE%20%C2%B7%20EN-F5A03A.svg" alt="Deutsch und Englisch">
<img src="https://img.shields.io/github/license/themicro1/HA-HMIP-Thermostate" alt="Lizenz">
</p>

Home-Assistant-Integration mit eigenen Karten für Homematic-IP-Heizungsgruppen an einer CCU oder OpenCCU.

![Hauskarte: alle Räume mit Ist, Soll, Grund und Ventilöffnung](docs/images/hauskarte.png)

## Wofür

**Das Wochenprogramm kennt den Alltag nicht.** Die CCU heizt nach Plan P1. Ob jemand da ist, ein Fenster offen steht oder die PV-Anlage Strom übrig hat, weiß sie nicht. Und wenn ein Raum kälter ist als gedacht, sieht man nicht, warum.

**Mit HA HMIP Thermostate** bleibt der Plan in der CCU. Die Integration legt Abweichungen für Anwesenheit, Fenster, PV, Urlaub und Kühlen darüber, schreibt das Ergebnis auf die Thermostate und zeigt pro Raum den Grund.

**Nicht alles muss Homematic sein.** Der Plan kommt aus einer Homematic-IP-Heizungsgruppe an der CCU. Alles andere kann aus jeder Integration in Home Assistant kommen: Temperatur- und Feuchtefühler, Fensterkontakte, motorische Fenster, Rollläden, Wetter, Personen und das EMS-Signal. Auch Thermostate anderer Hersteller lassen sich einbinden, als zusätzliches Bedienteil mit Abgleich von Soll, Modus und Boost, siehe [Thermostate anderer Hersteller](#thermostate-anderer-hersteller).

## Grundsatz

Die Integration entscheidet und schaltet nur, was direkt zur Heizung gehört: Sollwerte, Wochenprogramme, Heizen/Kühlen und den Offset der Thermostate. Für alles andere, wie Rollos, Lüftung, Entfeuchter oder Fenster, gibt sie nur Empfehlungen als Entitäten am Raumgerät. Entscheiden und schalten tut jemand anders, z. B. eine eigene Automation.

Bei der Auswahl von Sensoren zeigt die Integration nur passende an: Temperatur und Taupunkt in °C oder °F (Sensoren für Differenzen in K werden abgelehnt), Feuchte in %, Strahlung in W/m², Helligkeit in lx oder W/m². Für Taupunkt und Temperatur draußen gehen auch Wetter-Entitäten.

Auf die Thermostate schreibt die Integration nur in Räumen, in denen du „Auf Thermostate schreiben“ einschaltest. Anfangs ist das überall aus, sie zeigt dann nur an.

## Was sie kann

**Heizen**

- **Anwesenheit:** absenken, wenn alle weg sind oder bei Arbeit und Schule, vorheizen auf dem Heimweg
- **Urlaub und Gäste:** feste Temperatur per Schalter oder Kalender, Gäste zählen wie Bewohner
- **Feiertage:** jeder Raum heizt nach seinem Sonntagsprogramm, auf Wunsch wie samstags oder gar nicht anders
- **Fenster:** Kontakte und motorische Fenster senken den Raum ab
- **PV und Strompreis:** meldet das EMS „wärmer“, heizen die Räume in 1-K-Stufen vor

**Kühlen und Feuchte**

- **Kühlen:** eigenes Wochenprogramm P4, nie unter Taupunkt + 3 K, folgt dem Fußbodenheizungsaktor (FALMOT)
- **Feuchteschutz:** zu feuchte Räume bleiben warm, wenn es draußen trockener ist

**Anzeige und Empfehlung**

- **Rollo-Empfehlung:** auf, zu oder schattieren, nach Sonne, Verglasung und Wärmebilanz
- **Ventile und Fühler:** Ventilöffnung je Raum, Mittelwert aus mehreren Fühlern
- **Offset und Bedienteile:** Offset des Regel-Thermostats nachstellen, Bedienteile außerhalb der Gruppe abgleichen
- **Klima-Entität je Raum:** der normale Thermostat-Dialog von Home Assistant, die HmIP-Thermostate werden ausgeblendet

Alle Funktionen im Detail stehen weiter unten unter [Alle Funktionen](#alle-funktionen).

## Wie es aussieht

**Raumkarte mit Bogen.** Blau bis zur gemessenen Temperatur, orange darüber. Das Dreieck außen ist das Soll und lässt sich ziehen, die dunkle Kerbe ist der Plan. Ein Tipp auf „Automatik“ wählt den Modus, bei allem auf Zeit steht die Restdauer mit einem Knopf zurück. Der Rahmen zeigt den Grund (blau abgesenkt, orange erhöht, lila manuell, türkis Fenster, rot gestrichelt Störung), Hintergrund und Balken zeigen, wie stark der Raum heizt oder kühlt. Kompakt ist die Karte halb so hoch.

![Raumkarten mit Bogen und kompakte Raumkarten](docs/images/raumkarte.png)

**Einstellungen hinter dem Zahnrad.** Nur für Admins. Vorgaben stehen gestrichelt und kursiv im leeren Feld, eigene Werte des Raums sind blau umrandet.

![Einstellungen eines Raums als Popup](docs/images/raumkarte-einstellungen.png)

**Alles zu einem Raum.** Die Raumansicht zeigt die Rechenkette und das Wochenprogramm der CCU. P1 (Heizen) und P4 (Kühlen) lassen sich direkt dort bearbeiten und in die CCU speichern.

![Raumansicht mit Rechenkette und Wochenprogramm P1](docs/images/raumansicht.png)

**Geräteseite je Raum.** Jeder Raum ist ein Gerät in Home Assistant. Unter „Steuerung“ stehen das Thermostat des Raums, „Automatik“ und die Temperaturanhebung. Unter „Sensoren“ stehen Grund, Soll, Ventilöffnung und die Empfehlungen (Lüften, Entfeuchten, Rollo, sobald Fenster eingetragen sind). Unter „Konfiguration“ stehen die Schalter des Raums, unter „Diagnose“ der Taupunkt.

<p align="center"><img src="docs/images/geraeteseite.png" width="560" alt="Geräteseite eines Raums mit Steuerung, Sensoren, Konfiguration und Diagnose"></p>

<sub>Screenshots aus einer Demo-Installation mit Beispielräumen.</sub>

## So rechnet sie

| Plan P1 aus der CCU | Abweichung | Ergebnis am Thermostat |
|:---:|:---:|:---:|
| **21,0 °C** | alle weg **−1,5 K** | **19,5 °C** |

Jeder Raum zeigt diese Kette. Man sieht immer, welcher Wert gilt und warum, auch wenn eine Gruppe am Gerät auf manuell steht.

Mögliche Abweichungen: Anwesenheit, Fenster offen, EMS „wärmer“ (PV-Überschuss oder günstiger Strom), Urlaub, Gäste, manuell, Party, Feuchteschutz, Kühlen.

## Installation

**Voraussetzungen**

- Home Assistant 2026.10 oder neuer
- [Homematic(IP) Local for OpenCCU](https://github.com/sukramj/homematicip_local) für das Wochenprogramm
- Empfohlen: [Raumeigenschaften](https://github.com/themicro1/HA-Room-Properties) ([im Marketplace öffnen](https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-Room-Properties&category=integration)). Fenster und Heizart der Räume liegen dann an einer Stelle und bleiben synchron. Ist die Integration nicht installiert, weist die Einrichtung mit Link darauf hin; es geht auch ohne.

**Über den Marketplace (früher HACS)**

1. Vorher ein Backup von Home Assistant machen.
2. Auf den Knopf klicken, dann **Herunterladen**:

   [![Im Marketplace (HACS) öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-HMIP-Thermostate&category=integration)

   Ohne Knopf: Marketplace → ⋮ → **Benutzerdefinierte Repositories** → `https://github.com/themicro1/HA-HMIP-Thermostate`, Typ **Integration**.
3. Home Assistant neu starten.

**Versionen und Vorabversionen**

- Als Update bietet Home Assistant nur die veröffentlichten Releases an, zum Beispiel 0.14.0.
- Zwischenstände erscheinen als Vorabversion (Pre-release), zum Beispiel 0.14.1b1. Wer sie testen will, schaltet im Marketplace beim Repository den Schalter **Pre-release** ein. Die Entität ist anfangs deaktiviert und muss erst aktiviert werden. Wieder aus, und es gibt nur noch die normalen Releases.
- Eine bestimmte Version, auch zurück zu einer älteren: im Update-Dialog **Andere Version installieren**. Vorher ein Backup machen.
- Mit dem alten HACS (bis Home Assistant 2026.10): Repository öffnen → ⋮ → **Erneut herunterladen** → **Beta-Versionen anzeigen**.

**Von Hand:** den Ordner `custom_components/ha_hmip_thermostate` nach `/config/custom_components/` kopieren und Home Assistant neu starten.

## Einrichtung in Kürze

1. Integration hinzufügen:

   [![Integration hinzufügen](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_hmip_thermostate)

   oder **Einstellungen → Geräte & Dienste → Integration hinzufügen → HA HMIP Thermostate**.
2. Personen ankreuzen und Heizungsgruppen auswählen. Jede Gruppe wird ein Raum, Name, Bereich, Fühler, Regelfühler und Bedienteile werden automatisch eingetragen.
3. Je Raum über **Raum ändern** (Zahnrad am Raum) prüfen und ergänzen: Fühler, Personen, Absenkungen, Fenster.

   <img src="docs/images/screenshots/einrichtung-1-global.png" width="49%" alt="Schritt 1: Globale Einstellungen"> <img src="docs/images/screenshots/einrichtung-2-raeume.png" width="49%" alt="Schritt 2: Heizungsgruppen werden Räume">

   <img src="docs/images/screenshots/einrichtung-3-integration.png" width="70%" alt="Die Räume unter Geräte & Dienste, das Zahnrad öffnet „Raum ändern“">

   <sub>Links die globalen Einstellungen, rechts die Heizungsgruppen. Darunter die angelegten Räume, das Zahnrad je Raum öffnet „Raum ändern“.</sub>
4. Karte auf ein Dashboard legen:

   ```yaml
   type: custom:hmip-thermostate-card
   ```

   Für einen einzelnen Raum: `type: custom:hmip-thermostate-room-card` mit `area: <bereich>` und optional `compact: true`.
5. Erst wenn alles stimmt, in den Räumen **Auf Thermostate schreiben** einschalten (Zahnrad auf der Raumkarte oder Geräteseite des Raums).

Optional: den [Watchdog in der CCU](#watchdog-in-der-ccu) einrichten, damit die Thermostate bei einem Ausfall von Home Assistant auf ihren Plan zurückgehen.

> **Thermostate anderer Hersteller:** Eigene Timer, Wochenprogramme oder Zeitpläne am Gerät oder in dessen App abschalten. Sonst stellen Gerät und Integration abwechselnd den Sollwert um.

## Thermostate anderer Hersteller

Das Thermostat eines Raums ist immer eine Homematic-IP-Heizungsgruppe der CCU: Von ihr kommen Wochenprogramm und Planwert. Thermostate aus anderen Integrationen (z. B. Zigbee, Tado, generic_thermostat) können nicht in eine Homematic-IP-Gruppe, gehen aber als **zusätzliches Bedienteil** eines Raums:

- Der Bedienteil-Abgleich überträgt Soll, Modus und Boost in beide Richtungen zwischen Heizungsgruppe und Thermostat.
- Wochenprogramme, aktives Profil und Heizen/Kühlen schreibt die Integration nur auf Homematic-IP-Geräte, ein fremdes Bedienteil bekommt davon nichts.
- Eigene Timer und Wochenprogramme des Thermostats abschalten, sonst stellen Gerät und Abgleich abwechselnd den Sollwert um.

## Getestet mit

- **OpenCCU** 3.89.14.20261121
- **Homematic(IP) Local for OpenCCU** 2.13.0
- Home Assistant 2026.12.2 (Home Assistant OS 18.4)

**Geräte und Gateways in unserem Haus**, die die Integration nutzt:

| Gerät | Anzahl | Wofür |
|---|---|---|
| OpenCCU auf Raspberry Pi mit Funkmodul RPI-RF-MOD | 1 | Zentrale, Wochenprogramme, Verknüpfungen |
| HmIPW-DRAP (Wired Access Point) | 2 | Gateway für die Wired-Geräte |
| HmIP-HAP2 (Access Point) | 1 | zusätzlicher Funk-Zugangspunkt |
| HmIP-HEATING (Heizungsgruppe in der CCU) | 16 | ein Raum je Gruppe: Plan P1, P2/P3 von der Integration, P4 Kühlen, Sollwerte |
| HmIPW-WTH (Wandthermostat, Wired) | 16 | Regel-Thermostat und Bedienteil, Temperatur und Feuchte, Offset |
| HmIPW-STHD (Wandthermostat mit Display, Wired) | 2 | Regel-Thermostat in kleinen Räumen |
| HmIP-STHD, HmIP-WTH-2 (Funk) | je 1 | Regel-Thermostat, Bedienteil-Abgleich (Testraum) |
| HmIP-eTRV (Heizkörperthermostat) | 1 | Testgerät für Ventilöffnung und mehrere Temperaturfühler |
| HmIPW-FALMOT-C12 (Fußbodenheizungsaktor) | 2 | Ventilöffnung je Kanal, Heizen/Kühlen je Raum |
| HmIP-SWDO-I, HmIP-SWDM-B2, HmIP-SWDO (Fensterkontakte) | 6 | Absenkung bei offenem Fenster, Fenster für die Rollo-Empfehlung |
| HmIPW-DRBL4 (Rollladenaktor, Wired) | 5 | Rollläden der Fenster für die Rollo-Empfehlung |
| VELUX Dachfenster mit Außenrollladen, über Netatmo-Gateway (HomeKit) | 2 | Rollo-Empfehlung für Dachfenster mit 26° Neigung |
| Lüftungsknoten (Eigenbau, ESPHome) | 5 | zusätzliche Fühler für Raumtemperatur und Feuchte |
| Met.no (Wetter) | 1 | Taupunkt draußen, Bewölkung |

## Stand

Version 0.16.1. Die Integration rechnet, zeigt an und schreibt auf die Thermostate. **Kühlen ist bisher nur in den automatischen Tests geprüft**, nicht an echten Thermostaten, siehe [Kühlen](#kühlen).

---

# Ausführliche Beschreibung

## Alle Funktionen

- Wochenprogramm aus der CCU lesen, Planwert und nächsten Wechsel bestimmen
- Grund pro Raum, auch wenn eine Gruppe auf manuell steht
- Anwesenheit: Absenkung bei Arbeit/Schule und wenn alle weg sind, feste Temperatur bei „weiter weg“, Vorheizen nach Verlassen der Arbeits- oder Schulzone
- Urlaub als feste Temperatur über einen Schalter oder einen Kalender
- Gäste: Läuft ein Eintrag im Gästekalender, zählen Gäste in den markierten Räumen wie anwesende Personen
- Feiertage aus einem oder mehreren Kalendern laufen wie ein Sonntag, je Raum änderbar, siehe [Feiertage](#feiertage)
- Fenster aus anderen Quellen: Fensterkontakte (`binary_sensor`) oder motorische Fenster (`cover`, offen ab Position > 0)
- Manuelle Änderungen am Thermostat erkennen, mit wählbarem Ende, sowie Partymodus
- Temperaturanhebung, wenn das EMS „wärmer“ meldet (PV-Überschuss oder günstiger Strom, ein gemeinsames Signal): je Raum gar nicht, immer oder nur tagsüber, als feste Anhebung oder in 1-K-Stufen bis zu einem Maximum. Die nächste Stufe kommt erst, wenn die Hälfte der angehobenen Räume ihr Ziel erreicht hat.
- Kühlen mit eigenem Wochenprogramm P4, nie unter Taupunkt + 3 K, je Raum abschaltbar (**noch nicht am Gerät getestet**, siehe [Kühlen](#kühlen))
- Feuchteschutz: zu feuchte, kühle Räume bleiben mindestens 18 °C warm, wenn die Luft draußen trockener ist. Lüften und Entfeuchten werden nur empfohlen (Binärsensoren je Raum)
- Offset des Regel-Thermostats schreiben, wenn du es je Raum einschaltest
- Rollo-Empfehlung je Raum: auf, zu oder schattieren, mit Grund (nur Empfehlung)
- Binärsensor „Wärmepumpe: Anhebung erwünscht“, solange ein angehobener Raum sein Ziel noch nicht erreicht hat
- Profile P2 (Arbeit/Schule) und P3 (alle weg) aus P1 berechnen
- Raumtemperatur, Feuchte und ungünstigster Taupunkt aus mehreren Fühlern
- Offset-Vorschlag für den Regelfühler (nur Anzeige)
- Ventilöffnung je Raum aus Heizungsgruppe, Fußbodenheizungsaktor (FALMOT) und Heizkörperthermostaten (nur Anzeige), siehe [Ventilöffnung](#ventilöffnung)
- Abgleich von Bedienteilen (Thermostate außerhalb der Gruppe) in beide Richtungen: Sollwert, Modus und Boost, anfangs aus
- Karten für das ganze Haus und für einen Raum, farbig markiert nach Abweichung und Heizleistung, siehe [Karten](#karten)
- Modus direkt auf der Raumkarte: Automatik, Heizen, Kühlen, Aus, Wärmer, Kälter, Abwesend, Party und Urlaub mit Von und Bis, mit Restdauer und Knopf zurück
- Anzeige, welcher Benutzer oder welches Gerät von Hand verstellt hat
- Einstellungen des Raums direkt auf der Karte ändern (nur Admins)
- Verlauf von Soll, Ist und Ventilöffnung als Popup beim Klick auf die Raumkarte
- Wochenprogramme P1 und P4 direkt in der Raumkarte bearbeiten, P4 aus P1 mit wählbarer Differenz füllen
- Deutsch und Englisch

Zonen, Werte und Uhrzeiten stehen unter **Konfigurieren**, Abweichungen je Raum unter „Raum ändern“.

## Einrichtung im Detail

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen → HA HMIP Thermostate.** Personen ankreuzen, Heizungsgruppen auswählen. Jede Gruppe wird ein Raum, Name, Regelfühler und Bedienteile werden automatisch zugeordnet. Messen in einer Gruppe mehrere Thermostate die Temperatur (mehrere Heizkörperthermostate oder Wandthermostat und Heizkörperthermostate), werden alle als Temperaturfühler mit „Mittelwert“ eingetragen. Einzelne lassen sich über „Raum ändern“ abwählen. Für Räume, die schon vorher angelegt waren, erscheint stattdessen unter **Einstellungen → Reparaturen** ein Hinweis, über den man die Thermostate übernehmen oder es beim Wert der Gruppe lassen kann.

   **Vorausgefüllt:** Bereich, Temperatur- und Feuchtefühler und Fensterkontakte sind beim Anlegen schon eingetragen. Beim Ändern eines Raums werden leere Felder nur gefüllt, wenn unter „Regler und Fühler“ der Schalter **Fühler und Kontakte automatisch ergänzen** an ist (Standard: aus). Fensterkontakte, die in der CCU direkt mit einem Thermostat des Raums verknüpft sind, werden nicht eingetragen, sie senken dort von selbst ab. Die Seite „Fenster“ zeigt sie an. Eingetragen werden die Heizungsgruppe (bzw. ihre Thermostate) und weitere Fühler im Bereich des Raums, die die Raumluft messen. Nicht vorgeschlagen werden Taupunkt, Hitze- oder Komfortindex, Soll- und Außenwerte, Lüfter-Innen-/Außenfühler, Differenzen (K) und berechnete Sensoren (z. B. Thermal Comfort, Statistik). Was nicht passt, einfach entfernen.

   **Änderungen** (nur mit „automatisch ergänzen“): Kommt im Bereich ein Fühler oder Fensterkontakt dazu oder verschwindet ein eingetragener, erscheint unter **Einstellungen → Reparaturen** ein Hinweis. Darüber übernimmst bzw. entfernst du ihn. Was du abwählst, wird nicht noch einmal angeboten.
2. Die Zuordnung je Raum über „Raum ändern“ prüfen, Fühler und Personen ergänzen.

   **Raum ändern** (Zahnrad am Raum) öffnet ein Menü:
   - **Alles, Seite für Seite**: alle folgenden Seiten nacheinander. Ein neuer Raum geht immer so durch.
   - **Allgemeines**: Name, Kürzel, Heizungsgruppe oder Thermostat, Art, Bereich, Min/Max (aus dem Thermostat vorbelegt).
   - **Regler und Fühler**: Regelfühler, Bedienteile, Temperatur- und Feuchtefühler und wie sie kombiniert werden.
   - **Anwesenheit und Absenkung**: Personen, Gäste, Absenkungen, weit weg, Urlaub, Verzögerung (in Minuten) und Temperatur bei offenem Fenster.
   - **Anhebung und Komfort**: Anhebungen und Feuchtegrenzen.
   - **Fenster**: Fensterkontakte, danach die Fenster für die Rollo-Empfehlung.
   - **Speichern**: erst damit gelten die Änderungen.

   <details>
   <summary>Bilder: „Raum ändern“ und seine Seiten</summary>

   <img src="docs/images/screenshots/raum-0-menue.png" width="32%" alt="Menü „Raum ändern“"> <img src="docs/images/screenshots/raum-1-allgemeines.png" width="32%" alt="Allgemeines"> <img src="docs/images/screenshots/raum-2-fuehler.png" width="32%" alt="Regler und Fühler">

   <img src="docs/images/screenshots/raum-3-anwesenheit.png" width="32%" alt="Anwesenheit und Absenkung"> <img src="docs/images/screenshots/raum-4-komfort.png" width="32%" alt="Anhebung und Komfort"> <img src="docs/images/screenshots/raum-5-kuehlen.png" width="32%" alt="Kühlen">

   <img src="docs/images/screenshots/raum-6-fenster.png" width="32%" alt="Fenster">

   </details>

3. Karte auf ein Dashboard legen:

```yaml
type: custom:hmip-thermostate-card
```

Optional: `title: Mein Titel`. Wird die Karte nicht gefunden, den Browser-Cache leeren.

### Karte für einen Raum

Zeigt einen Raum mit Bogen, Modus und Einstellungen, siehe [Raumkarte](#raumkarte). Beim Hinzufügen einer Karte „HA HMIP Thermostate: Raum“ wählen und den Bereich einstellen, oder in YAML:

```yaml
type: custom:hmip-thermostate-room-card
area: e_esszimmer
```

| Option | Bedeutung |
|---|---|
| `area` | Bereich. Bei einem offenen Raum passt jeder seiner Bereiche. |
| `compact: true` | Kompakte Karte: halbe Höhe, ohne Bogen, der Modus nur als Symbol. |
| `room` | Statt `area`: Name oder Kürzel des Raums, falls ein Bereich mehrere Räume hat. |

Beide Karten sind für 8 von 12 Spalten gemacht (`grid_options: {columns: 8}`). In einem Abschnitt mit doppelter Breite (`column_span: 2`) stehen dann drei nebeneinander.

## Feiertage

An einem Feiertag gilt in jedem Raum das Sonntagsprogramm, auch für die Absenkungen P2 und P3 und beim Kühlen für P4. Die Karte nennt den Grund, z. B. „Erster Weihnachtstag, Plan wie Sonntag“.

1. In Home Assistant die Integration **Feiertag** (Holiday) hinzufügen, Land und Bundesland wählen. Sie legt einen Kalender an.
2. Bei HA HMIP Thermostate unter **Konfigurieren** diesen Kalender als **Feiertagskalender** auswählen. Mehrere sind möglich, z. B. ein eigener Kalender für Brückentage.
3. Wer möchte, schaltet dort **Heiligabend und Silvester wie Feiertage behandeln** ein (Standard: aus). Das gilt den ganzen Tag und geht auch ohne Kalender.

Es zählen nur ganztägige Termine, davon aber alle. Ein Kalender mit Geburtstagen eignet sich also nicht.

**Je Raum** wählst du „wie Sonntag“ (Standard), „wie Samstag“ oder „ignorieren“, auf der Karte unter Einstellungen → Anwesenheit und Absenkung oder über „Raum ändern“. Ein Sonntag bleibt immer ein Sonntag.

Urlaub, Abwesenheit, offene Fenster und Änderungen von Hand gehen wie immer vor. P1 in der CCU bleibt unverändert: An dem Tag schreibt die Integration nur Sollwerte, und nur in Räumen mit „Auf Thermostate schreiben“. Schaltet die CCU nach dem Programm des Wochentags, stellt die Integration den Wert nach einigen Sekunden wieder richtig. Fällt Home Assistant aus, läuft das normale Programm des Wochentags.

Die Kalender werden stündlich und bei Änderungen für die nächsten 10 Tage gelesen, deshalb stimmt auch der nächste Wechsel über Mitternacht. Die Hauskarte zeigt den nächsten Feiertag in diesem Zeitraum.

## Anhebung in Stufen

Unter „Raum ändern“ bei „Anhebung in 1-K-Stufen bis“ ein Maximum eintragen, zum Beispiel 23 °C. Ohne Eintrag bleibt es bei der festen Anhebung. Meldet das EMS „wärmer“, beginnen alle Räume mit Stufen bei +1 K. Haben mindestens die Hälfte dieser Räume ihr Ziel erreicht, folgt +2 K und so weiter, bis jeder Raum sein Maximum hat. Meldet das EMS nicht mehr „wärmer“, geht es zurück auf 0. Die Stufe übersteht einen Neustart.

## Kühlen

> ⚠️ **Noch nicht getestet:** Das Umschalten auf Kühlen und das Kühlen selbst sind bisher nur in den automatischen Tests geprüft, nicht an echten Thermostaten. Ob die Geräte HEATING_COOLING und ACTIVE_PROFILE wie erwartet übernehmen, zeigt erst die nächste Kühlsaison. Bis dahin bitte beim ersten Kühlen genau hinschauen oder den Schalter „Kühlen“ in den Räumen ausschalten.

Ob ein Raum heizt oder kühlt, entscheidet je Raum (Raum ändern → Kühlen):

- **FALMOT:** Hängen die Thermostate des Raums an einem Fußbodenheizungsaktor (HmIPW-FALMOT), folgt der Raum dessen „Betriebsmodus“. Die Zuordnung liest die Integration aus den Verknüpfungen der CCU (beim Start und alle 6 Stunden, nur lesend). Zwei FALMOTs können verschieden stehen. Auf Kühlen und P4 schaltet hier die CCU selbst, die Integration schreibt dafür nichts.
- **Ohne FALMOT, „Gruppe“:** wie bisher die Entität unter **Konfigurieren** („Heizen / Kühlen“).
- **Ohne FALMOT, „Allein“:** eine eigene Entität des Raums (Zustand cooling, cool, kühlen oder on bedeutet Kühlen).
- **Kühlen aus** (unter Allgemeines): Der Raum kühlt nie, die Seite „Kühlen“ verschwindet.

Beim Kühlen gilt:

- **Grundwert ist P4.** Du pflegst P4 in der CCU oder in der Raumkarte wie P1. Zum Start füllt die Aktion `ha_hmip_thermostate.fill_cooling_profile` (oder in der Raumkarte „P1 → P4 mit Differenz …“) P4 mit P1 plus einer Differenz (Vorgabe 2 K), in der Gruppe und in den Bedienteilen. Danach bleibt P4 unberührt, nur die Bedienteile bekommen Änderungen der Gruppe.
- **Umschalten (ohne FALMOT):** In Räumen mit „Auf Thermostate schreiben“ stellt die Integration Gruppe und Bedienteile auf Kühlen (Parameter HEATING_COOLING) und aktiviert P4. Zurück beim Heizen entsprechend.
- **Untergrenze:** Taupunkt im Raum + 3 K (unter **Konfigurieren** änderbar).
- **Spiegelbildlich:** Abwesenheit hebt um die Absenkwerte an, das EMS-Signal senkt ab (fest oder in Stufen, bis zur Taupunktgrenze). Fenster offen, Urlaub und „weiter weg“ schalten das Kühlen praktisch ab (so warm wie erlaubt).
- Räume mit ausgeschaltetem Schalter „Kühlen“ bleiben auf Heizen und zeigen „Kühlen aus“.

## Feuchte

Ab welcher relativen Feuchte ein Raum als zu feucht gilt (Vorgabe 65 %) und wie warm er dann mindestens bleibt (Vorgabe 18 °C), stellst du unter **Konfigurieren** ein, je Raum auch abweichend. Die Mindesttemperatur gilt beim Heizen, auch bei Abwesenheit, aber nur, wenn der Raum kälter als 20 °C ist (einstellbar) **und** der Taupunkt draußen niedriger ist als im Raum. Sonst bringt Heizen gegen die Feuchte nichts. Bei offenem Fenster gilt sie nicht.

**Taupunkt draußen:** Unter **Konfigurieren** wählst du einen Taupunkt-Sensor oder eine Wetter-Entität (`weather.*`). Bei einer Wetter-Entität wird ihr Attribut `dew_point` genommen (Met.no liefert es), sonst wird der Taupunkt aus Temperatur und Feuchte berechnet. Wählst du nichts, nimmt die Integration automatisch die erste Wetter-Entität mit Taupunkt, also normalerweise die von Met.no, die in jedem Home Assistant dabei ist. Ein eigener Sensor vor Ort ist genauer als der Modellwert des Wetterdienstes. Gibt es weder Sensor noch passende Wetter-Entität, bleiben Mindesttemperatur und Lüftung aus.

Für Lüftung, Entfeuchter und Fenster gibt es je Raum nur **Empfehlungen** als Binärsensoren am Raumgerät:

- **Entfeuchten empfohlen** ist an, solange der Raum zu feucht ist, und geht aus, wenn die Feuchte 5 % unter der Grenze liegt.
- **Lüften empfohlen** ebenso, aber nur, wenn der Taupunkt draußen niedriger ist als im Raum.

Attribute: Feuchte, Grenze und ob es draußen trockener ist. Was daraus folgt, entscheidet deine eigene Automation.

## Ventilöffnung

Wie weit die Ventile eines Raums offen sind, liest die Integration aus drei Quellen, die voneinander abweichen können:

- **Heizungsgruppe:** Sensor „Ventil-Öffnungsgrad“ der Gruppe in Homematic IP Local.
- **Fußbodenheizungsaktor (HmIPW-FALMOT):** „Level“ je Kanal. Welche Kanäle zum Raum gehören, steht in den Verknüpfungen der CCU (Kanal → Thermostat), gelesen beim Start und alle 6 Stunden, nur lesend.
- **Heizkörperthermostat (eTRV):** Sensor „Ventil-Öffnungsgrad“ des Geräts.

Angezeigt wird:

- **Ein Ventilgerät** im Raum (ein FALMOT mit einem oder mehreren Kanälen, oder ein TRV): nur der größte Wert, im Kopf der Raumansicht und auf der Kachel. Hat der FALMOT mehrere Kanäle für den Raum, stehen sie unter „Fühler und Taupunkt“.
- **Mehrere Ventilgeräte** (z. B. FALMOT und TRV, oder zwei TRVs): im Kopf „Ventil (max.)“, unter „Fühler und Taupunkt“ jede Quelle einzeln mit Gruppe, Gerät und Kanälen.

Dazu gibt es je Raum den Sensor **Ventilöffnung** (größter Wert, Attribut `sources` mit allen Quellen).

Homematic IP Local legt die Ventil-Sensoren von Gruppen und TRVs **deaktiviert** an. Findet die Integration im Raum deaktivierte Ventil-Sensoren, die Werte bringen würden, nennt die Karte sie unter „Fühler und Taupunkt“, auch wenn andere Quellen Werte liefern, damit du sie dort aktivieren kannst. Der Sensor einer Gruppe zählt nur, wenn im Raum ein Heizkörperthermostat ist; mit einem FALMOT allein liefert die Gruppe keinen Wert. Nach dem Aktivieren erscheinen die Werte ohne Neuladen der Integration.

## Klima-Entität je Raum

Jeder Raum hat eine eigene Klima-Entität auf seinem Gerät „HMIP <Raum>“. Antippen öffnet den Thermostat-Dialog von Home Assistant mit Ring, Soll − / + und Modus.

- **Ist:** Temperatur und Feuchte aus den Fühlern des Raums, wie auf der Karte.
- **Soll:** was die Integration für den Raum will. Schreibt sie im Raum nicht, das Soll der Heizungsgruppe.
- **Heizt/Kühlt/Ruht:** aus der Ventilöffnung, ohne Ventilwert aus der Gruppe.
- **Soll ändern:** wie eine manuelle Änderung auf der Karte, mit denselben Endbedingungen (Stunden, Schaltpunkt, Abwesenheit). Darf die Integration im Raum nicht schreiben, geht der Wert direkt an die Heizungsgruppe, wie in der HmIP-App.
- **Modi:** *Auto* = Plan, eine manuelle Änderung oder Party endet. *Heizen* (beim Kühlen *Kühlen*) hält das aktuelle Soll fest. *Aus* schaltet die Heizungsgruppe aus.
- **Preset:** nur *Boost*, an die Gruppe durchgereicht. Die Wochenprogramme schaltet die Integration selbst.
- Attribute: `reason` (Grund), `until` (bis wann), `device_target` (Soll an der Gruppe), `writing`.

**HmIP-Thermostate ausblenden** (Schalter, anfangs ein): Heizungsgruppen und Thermostate der Räume werden in Home Assistant ausgeblendet (nicht im automatischen Bereichs-Dashboard) und Assist, Alexa und Google nicht mehr angeboten. So gibt es je Bereich nur noch die Klima-Entität des Raums. Geändert wird nur, was die Integration selbst geändert hat: Ein Thermostat, das du selbst ausgeblendet oder nicht freigegeben hast, bleibt so. Schalter aus oder Integration entfernen macht alles rückgängig. Die Integration selbst liest und schreibt die Thermostate weiter.

## Offset schreiben

Der Offset-Vorschlag (Raumfühler gegen Regel-Thermostat, Median über 30 Minuten) wird geschrieben, wenn du im Raum **Offset schreiben** einschaltest. Regeln:

- nur in 0,5-K-Schritten, im Bereich −3,5 bis +3,5 K
- höchstens alle 6 Stunden und nur bei mindestens 0,5 K Abweichung
- nicht, wenn die Fühler in den 30 Minuten um mehr als 1,5 K schwanken (Kochen, Sonne)
- geschrieben wird `TEMPERATURE_OFFSET` im MASTER-Parametersatz, Kanal 1. Die Integration prüft vorher, ob es den Parameter gibt.
- Am Anschlag kommt eine Meldung: Der Fühler sitzt dann vermutlich ungünstig.

Der Schalter ist anfangs aus, damit bestehende Offsets (z. B. E 2 +1,5 K) nicht ungefragt überschrieben werden.

## Rollo-Empfehlung

Für Räume, bei denen du **Fenster** einträgst, gibt es den Sensor „Rollo-Empfehlung“ mit `open`, `closed` oder `shade` und einem Grund. Es wird nur empfohlen, deine Rolloautomatik entscheidet selbst.

- Fenster trägst du unter **Raum ändern → Fenster** ein: erst die Fensterkontakte, dann je Fenster Name, Kontakte und Rollläden (mehrere Kontakte je Fenster, z. B. gekippt und offen, und ein Rollladen für mehrere Fenster sind möglich), Himmelsrichtung (Nord 0°, Ost 90°, Süd 180°, West 270°), Neigung (90° senkrecht, kleiner für Dachfenster, z. B. 35°) und Verglasung. Ein neues Fenster bekommt die zuletzt gewählte Verglasung vorbelegt. Fenster lassen sich dort auch wieder entfernen. Nur Fenster mit Rollladen eintragen: Die Fensterliste dient nur der Rollo-Empfehlung, für die Heizung wird damit nicht gerechnet. Fenster ohne Rollladen müssen nicht angelegt werden, für das Absenken bei offenem Fenster reicht ihr Kontakt. Bei Keller-, verbauten oder dauerhaft verschatteten Fenstern „Sonne erreicht das Fenster“ ausschalten: Dann zählt nur der Wärmeverlust, und die Empfehlung ist „Rollladen bei Kälte zu“.
- **Fenster vorschlagen:** Gibt es im Bereich des Raums Fensterkontakte oder Rollläden, schlägt der Dialog daraus Fenster vor. Aus den Namen werden typische Wörter entfernt (Rollladen, Rollo, Jalousie, Kontakt, Sensor, geöffnet, gekippt, Steuerung …, auch auf Englisch, Französisch, Niederländisch, Italienisch und Spanisch), dazu Raumname, Bereich und Raumkürzel. Kontakt und Rollladen desselben Fensters werden zu einem Vorschlag zusammengefasst, auch wenn die Namen nur ähnlich sind („Terasse“ und „Terassentür“). Schon eingetragene Fenster werden nicht noch einmal vorgeschlagen. Eigene Wörter zum Entfernen trägst du unter **Konfigurieren** ein, mehrere mit Komma getrennt (z. B. `Antrieb, Somfy, EG`).
- Jedes Fenster kann einen Namen haben. Der Sensor heißt dann „Rollo-Empfehlung <Name>“.
- Räume, bei denen die Richtungen noch als Text (`180, 225/35`) eingetragen sind, rechnen weiter wie bisher. Beim nächsten Bearbeiten der Fenster wird daraus die Liste.
- Ob die Sonne auf ein Fenster scheint, folgt aus Sonnenhöhe und -richtung (`sun.sun`) und der Ausrichtung des Fensters.
- Unter **Konfigurieren** kannst du einen Strahlungssensor wählen (z. B. `sensor.aktuelles_wetter_solarstrahlung`). Unter 200 W/m² (einstellbar) zählt die Sonne nicht.

| Lage | Empfehlung |
|---|---|
| Nacht, oder dunkler als die Dunkel-Schwelle | zu |
| Raum braucht Wärme, Sonne oder Himmelslicht bringen mehr, als das Fenster verliert | auf |
| Raum braucht Wärme, Fenster verliert mehr | zu (bei Tag oder hell erst, wenn es mindestens 20 W/m² mehr verliert) |
| Sonne auf dem Fenster, Raum mindestens 0,5 K über Soll oder Kühlen | schattieren |
| keine Sonne, Raum warm genug | auf |

**Je Fenster und für den Raum:** Mit mehreren Fenstern gibt es zusätzlich je Fenster einen Sensor („Rollo-Empfehlung Fenster 1 (180)“). Der Raum-Sensor fasst zusammen: schattieren, sobald ein Fenster es braucht, auf, sobald eines mehr bringt als es verliert, zu nur, wenn alle zu sind.

**Gewichtung und Hysterese:**

- Nachts oder dunkler als „dunkel unter“ (Vorgabe 10 W/m²) eher zu, tags oder heller als „hell über“ (Vorgabe 60 W/m²) eher auf. Die Helligkeit kommt aus einem eigenen Sensor (z. B. Lux, dann die Schwellen in Lux einstellen) oder aus dem Strahlungssensor. Zwischen den beiden Schwellen bleibt es, wie es war.
- Ein Wechsel nach der Wärmebilanz braucht 5 W/m² Vorsprung.
- Eine neue Empfehlung wird erst gezeigt, wenn sie 15 Minuten lang gilt. Das Attribut „Wechselt bald zu“ zeigt sie vorher an.

**Wärmebilanz je m² Fenster:** Die Fläche kürzt sich heraus, der Rahmen wird vernachlässigt. Gewinn = Sonne auf dem Fenster × g-Wert, Verlust = U-Wert × (innen − außen). Die direkte Sonne wird aus der waagerecht gemessenen Strahlung, der Sonnenhöhe und dem Einfallswinkel geschätzt (höchstens 900 W/m²). Bei Bewölkung oder ohne Sonne auf dem Fenster zählt nur das Himmelslicht (senkrechte Fenster sehen den halben Himmel). Die Verglasung wählst du je Fenster; unter **Konfigurieren** steht die Vorgabe für Fenster ohne eigene Angabe:

| Fenster | U-Wert | g-Wert |
|---|---|---|
| Einfachglas | 5,8 | 0,85 |
| Kasten- oder Verbundfenster | 2,5 | 0,75 |
| Altes Isolierglas (vor etwa 1995) | 2,8 | 0,75 |
| Zweifach-Wärmeschutzglas (Vorgabe) | 1,1 | 0,60 |
| Dreifach-Wärmeschutzglas | 0,6 | 0,50 |
| Sonnenschutzglas zweifach | 1,1 | 0,35 |
| Sonnenschutzglas dreifach | 0,6 | 0,30 |

Bei klarem Himmel strahlt das Glas zusätzlich Wärme gegen den kalten Himmel ab, bei Wolken oder Nebel kaum. Dafür kommen bis zu 0,5 W/m²K auf den U-Wert, gewichtet mit dem Anteil des Himmels, den das Fenster sieht (flach liegend ganz, senkrecht die Hälfte, Dachfenster dazwischen) und mit dem klaren Anteil des Himmels. Die Bewölkung kommt aus der Wetter-Entität (`cloud_coverage`, z. B. Met.no), ohne sie wird 50 % angenommen. Eine warme Kante wirkt nur am Glasrand und ändert die Bilanz um etwa 0,1 W/m²K, sie wird nicht eigens berücksichtigt.

Die Außentemperatur kommt aus einem Sensor oder einer Wetter-Entität, ohne Auswahl aus der ersten Wetter-Entität (z. B. Met.no). Ohne Strahlung oder Außentemperatur gilt die einfache Regel: Sonne auf dem Fenster heißt auf. Tageslicht wird nicht bewertet, nur Wärme. Gewinn und Verlust stehen als Attribute am Sensor.

### Fenster und Heizart aus Raumeigenschaften

Ist die Integration [Raumeigenschaften](https://github.com/themicro1/HA-Room-Properties) eingerichtet und geladen, kommen die Fenster eines Raums von dort, aus allen Bereichen des Raums: dem Bereich und den **weiteren Bereichen** (Raum ändern → Allgemeines, z. B. Küche, Essen und Wohnen eines offenen Wohnbereichs). Der Fenster-Dialog zeigt sie dann nur an, mit dem Hinweis „Verwaltet in Raumeigenschaften“. Änderungen kommen sofort an, die Rollo-Empfehlung wird neu berechnet; ändern sich Zahl oder Namen der Fenster, lädt die Integration neu. Auch die **Heizart** kommt von dort; das Feld fehlt dann unter „Allgemeines“, der eigene Wert bleibt gespeichert.

Die Einrichtung, die globalen Einstellungen und der Fenster-Dialog zeigen, ob Raumeigenschaften fehlt (mit Link zum Installieren), nur noch eingerichtet werden muss oder schon genutzt wird. Nötig ist Raumeigenschaften 0.2.0 oder neuer, auf eine ältere Version wird hingewiesen. Ändert sich dort später die Schnittstelle, steht beim Start und dann einmal am Tag eine Warnung im Protokoll. Passt sie nicht mehr zu dieser Version, gelten die zuletzt erhaltenen Fenster und die eigene Heizart, bis du HA HMIP Thermostate aktualisierst.

Eindeutige neue Fenster übernimmt Raumeigenschaften ab 0.3.0 von selbst, wenn das dort eingeschaltet ist (Vorgabe). Alle anderen sind erst Vorschläge, du übernimmst sie dort im Panel unter **Vorschläge**. Solange ein Raum dort keine Fenster hat oder Fenster dort abgeschaltet sind, gilt seine eigene Liste und lässt sich hier ändern.

Gibst du einem Fenster in Raumeigenschaften einen Namen, übernimmt ihn die eigene Fensterliste des Raums von selbst. Erkannt wird das Fenster an gemeinsamen Kontakten und Rollläden, ohne solche an Richtung und Neigung; ist es nicht eindeutig, bleibt der bisherige Name.

Sonst bleibt die eigene Fensterliste unverändert. Sie gilt wieder, sobald Raumeigenschaften nicht mehr eingerichtet ist. Solange es eingerichtet, aber noch nicht geladen ist (z. B. beim Start), gelten die zuletzt erhaltenen Fenster. Wird Raumeigenschaften entfernt, bietet eine Reparatur an, diese Fenster in die Räume zu übernehmen; überschrieben wird nur auf deine Bestätigung.

## Aktionen

`set_override`, `clear_override`, `start_party` und `stop_party`, jeweils mit dem Gerät des Raums. `export_watchdog_script` gibt das Programm für den Watchdog in der CCU zurück.

## Karten

**Markierung:** Jede Raumkachel, die Raumkarte und der Kopf der Raumansicht sind dezent markiert.

| Rand | Bedeutung |
|---|---|
| unauffällig | Soll wie im Plan |
| blau | abgesenkt (Arbeit/Schule, alle weg, weiter weg, Urlaub …) |
| orange | erhöht (EMS wärmer, Vorheizen, Feuchteschutz …) |
| lila | manuell, übersteuert oder Party |
| türkis | Fenster offen |
| rot gestrichelt | Störung: keine Werte, kein Wochenprogramm, am Gerät aus |

Abgesenkt und erhöht vergleichen Soll und Plan, beim Kühlen also mit P4.

| Hintergrund | Bedeutung |
|---|---|
| kräftig orange | heizt stark: Ventil ab 60 % |
| leicht orange | heizt: Ventil ab 5 % |
| neutral | tut nichts |
| leicht blau | kühlt: Ventil ab 5 % |
| kräftig blau | kühlt stark: Ventil ab 60 % |

Ohne Ventilwert zählt der Abstand von Raumtemperatur und Soll: ab 0,3 K „heizt“ (bzw. „kühlt“), ab 1,5 K „stark“. Der Zustand steht zusätzlich als Text auf der Karte, unten zeigt ein Balken den größten Ventilwert.

### Raumkarte

![Moduswahl der Raumkarte](docs/images/raumkarte-modus.png)

**Soll ändern:** mit − und +, durch Ziehen am Dreieck oder mit den Pfeiltasten. Das ist eine manuelle Änderung mit den Endbedingungen des Raums. − und + werden 1,5 Sekunden nach dem letzten Tippen gesendet. Stellst du das Soll auf den Wert der Automatik, gilt wieder die Automatik.

**Modus:** ein Tipp auf „Automatik“, auf der kompakten Karte auf das Symbol.

| Modus | Wirkung | Ende |
|---|---|---|
| Automatik | Plan, Anwesenheit, EMS und alles andere | – |
| Heizen, Kühlen | hält das Soll fest, ohne Plan. Es geht nur, was die Anlage gerade tut. | bis auf Widerruf, oder wenn die Anlage zwischen Heizen und Kühlen wechselt |
| Aus | schaltet die Heizungsgruppe aus | bis auf Widerruf |
| Wärmer, Kälter | +2 K oder −2 K | nach 3 Stunden, früher beim nächsten Schaltpunkt im Plan |
| Abwesend | sofort die Absenkung „alle weg“, ohne Verzögerung | sobald jemand aus diesem Raum kommt oder geht. Ohne Personen bis auf Widerruf |
| Party | eigene Temperatur | nach der gewählten Dauer |
| Urlaub | Urlaubstemperatur, für das ganze Haus oder nur den Raum | von und bis mit Uhrzeit, auch im Voraus |

**Restdauer und zurück:** Solange etwas auf Zeit gilt, steht auf der Karte, wie lange noch. Der Pfeil im Ring beendet es sofort. Er geht einen Schritt zurück: Wer während der Party am Soll gedreht hat, landet wieder bei der Party. Während eines Urlaubs für das ganze Haus gibt er nur diesen Raum frei. Einen Urlaub durch Schalter oder Kalender beenden nur diese.

**Details (Diamant):** gefühlte Temperatur, Taupunkt, absolute Feuchte, die Rechenkette, die letzten Änderungen von Hand, Personen, Fenster und die Rollo-Empfehlung. Bei Änderungen steht der Benutzer von Home Assistant oder das Gerät. Meldet nur die Heizungsgruppe die Änderung, steht dort die Gruppe.

**Einstellungen (Zahnrad, nur Admins):** Zeitplan, Dauer manueller Änderungen, Heizart, Grenzwerte, Offset, „Anwesenheit und Absenkung“ (ohne Personen), „Anhebung und Komfort“ und die Schalter des Raums. Leere Felder zeigen die Vorgabe gestrichelt und kursiv, eigene Werte sind blau umrandet, das × setzt sie zurück. Fühler, Fenster und Personen bleiben unter „Raum ändern“. Zeitplan, Schalter und Einstellungen ändern auch in der Raumansicht nur Admins.

**Verlauf:** Ein Klick auf eine freie Stelle der Raumkarte oder auf den Kopf der Raumansicht öffnet ein Popup mit Soll, Ist und Ventilöffnung der letzten 24 Stunden, 3 oder 7 Tage. Links steht die Temperatur in °C, rechts die Ventilöffnung in %. Mit Maus, Finger oder Pfeiltasten lassen sich die Werte zu jedem Zeitpunkt ablesen. In der Hauskarte öffnet ein Klick auf eine Kachel wie bisher die Raumansicht, dort steht der Knopf „Verlauf“.

![Popup mit dem Verlauf von Soll, Ist und Ventilöffnung](docs/images/verlauf.png)

Die Werte kommen aus der Aufzeichnung (Recorder) von Home Assistant, aus den Sensoren „Soll“ und „Ventilöffnung“ des Raums. Der Verlauf reicht deshalb nur so weit zurück, wie Home Assistant aufzeichnet (normalerweise 10 Tage). Sind die Sensoren von der Aufzeichnung ausgenommen oder deaktiviert, fehlt ihre Linie. „Soll“ ist der von der Integration berechnete Wert, wie auf der Karte.

**Wochenprogramm bearbeiten:** Unter „Zeitplan“ einen Tag antippen. Je Zeitraum lassen sich das Ende (5-Minuten-Raster) und die Temperatur ändern, Zeiträume teilen oder löschen (höchstens 13 je Tag) und der Tag auf andere Tage übernehmen. „In CCU speichern“ schreibt das ganze Wochenprogramm in die Gruppe und ihre Bedienteile, auch wenn „Auf Thermostate schreiben“ aus ist: Es ist eine ausdrückliche Änderung von dir. P2 und P3 rechnet die Integration danach wie gewohnt neu. In Räumen mit dem Schalter „Kühlen“ gibt es die Reiter P1 und P4 und den Knopf **P1 → P4 mit Differenz …**: Differenz in 0,5-K-Schritten wählen, Vorschau für heute ansehen, dann „P4 überschreiben“. Jedes Speichern ist viel Funkverkehr (Duty Cycle), deshalb nur gezielt speichern.

**Geräteseite in Home Assistant:** Selten gebrauchte Schalter stehen unter „Konfiguration“, der Taupunkt unter „Diagnose“. Beides ist auf der Geräteseite eingeklappt und erscheint nicht als Kachel im automatischen Bereichs-Dashboard. Vorne bleiben Automatik, Temperaturanhebung, Soll, Grund, Ventilöffnung und die Empfehlungen.

## Schalter

| Schalter | Anfangs | Bedeutung |
|---|---|---|
| Aktiv | ein | Hauptschalter |
| Nur anzeigen | ein | Es wird nichts geschrieben |
| Urlaub | aus | Alle Räume bekommen die Urlaubstemperatur |
| Automatik (je Raum) | ein | Der Raum macht mit |
| Abwesenheit berücksichtigen (je Raum) | ein | Aus: Der Raum wird bei Abwesenheit nicht abgesenkt. Eine einzelne Absenkung schaltest du mit 0 K ab. |
| Kühlen (je Raum) | ein | Der Raum macht beim Kühlen mit |
| Feuchteschutz (je Raum) | ein | Mindesttemperatur und Geräte gegen Feuchte |
| Offset schreiben (je Raum, nur mit Regel-Thermostat) | aus | Schreibt den Offset-Vorschlag auf das Regel-Thermostat |
| HmIP-Thermostate ausblenden | ein | Gruppen und Thermostate der Räume ausblenden und Sprachassistenten nicht anbieten, rückgängig mit aus |
| Watchdog-Herzschlag | aus | Meldet der CCU alle 2 Minuten, dass Home Assistant läuft |
| Auf Thermostate schreiben (je Raum) | aus | Profile, aktives Profil und Sollwerte des Raums schreiben |
| Bedienteil-Abgleich (je Raum) | aus | Sollwert, Modus und Boost zwischen Gruppe und Bedienteilen angleichen |

Der Abgleich schreibt nur, wenn „Nur anzeigen“ aus ist und Aktiv, Automatik und Bedienteil-Abgleich ein sind. Vorher eine eigene Automation mit derselben Aufgabe deaktivieren, sonst schreiben beide.

## Was geschrieben wird

Gilt nur für Räume mit „Auf Thermostate schreiben“, solange Aktiv und Automatik ein sind, „Nur anzeigen“ aus ist und geheizt wird.

1. **Wochenprogramme.** P1 bleibt dein normales Programm und wird nur gelesen. P2 (Arbeit/Schule) und P3 (alle weg) werden daraus berechnet und in die Gruppe geschrieben, die Bedienteile bekommen dazu P1 der Gruppe. Wochenprogramme bekommen nur Homematic-IP-Thermostate. Geschrieben wird nur, wenn sich etwas geändert hat. P2 und P3 nicht in der CCU bearbeiten, sie werden überschrieben.
2. **Aktives Profil.** Je nach Anwesenheit P1, P2 oder P3, in Gruppe und Bedienteilen.
3. **Zurück auf Automatik**, wenn eine manuelle Änderung oder die Party vorbei ist.
4. **Sollwerte auf Zeit** für alles, was kein Profil ist: Übersteuerung, Party, Fenster, Urlaub, weiter weg, Vorheizen und Anhebung. HmIP hält so einen Wert bis zum nächsten Schaltpunkt, danach setzt die Integration ihn erneut. Kurz vor einem Schaltpunkt wartet sie, damit sie der CCU nicht zuvorkommt.

Jeder Wert wird höchstens alle 20 Sekunden geschrieben (eine frühere Änderung folgt danach) und erst ab 0,5 K Unterschied. Eigene Änderungen werden nicht als manuelle Übersteuerung gewertet. Beim Kühlen schreibt die Integration nichts. An einem Feiertag schaltet die CCU weiter wie am Wochentag, die Integration setzt danach jeweils den Sollwert des Feiertags.

## Watchdog in der CCU

Fällt Home Assistant aus, würden Absenkungen oder Sollwerte auf Zeit stehen bleiben. Der Watchdog stellt dann alle Gruppen und Bedienteile auf P1 und Automatik.

1. In der CCU zwei Systemvariablen anlegen: `HMIP_Thermostate_Heartbeat` (Zahl) und `HMIP_Thermostate_Watchdog` (Logikwert).
2. In Home Assistant unter Entwicklerwerkzeuge → Aktionen `ha_hmip_thermostate.export_watchdog_script` ausführen und das Skript kopieren.
3. In der CCU ein Programm anlegen: Bedingung Zeitsteuerung jede Minute, Aktion „Skript“ mit dem kopierten Text.
4. In Home Assistant den Schalter „Watchdog-Herzschlag“ einschalten.

Ohne Herzschlag greift der Watchdog nach 10 Minuten (unter **Konfigurieren** änderbar, danach das Skript neu erzeugen). Ist Home Assistant zurück, kommt eine Meldung, und die Integration stellt den richtigen Zustand wieder her. Fehlen die Systemvariablen oder scheitert der Herzschlag, meldet Home Assistant „Watchdog arbeitet nicht“.

## Übersetzungen

Texte der Oberfläche liegen in `translations/<sprache>.json`, Texte der Karte oben in `www/hmip-thermostate-card.js`. Für eine neue Sprache beide ergänzen. Fehlende Texte erscheinen auf Englisch.

## Entwicklung

```
pip install -r requirements_test.txt
python -m pytest tests
```

Die Rechenkette liegt ohne Home-Assistant-Abhängigkeit in `core/`.

**Release erstellen:** Version in `manifest.json` und `const.py` erhöhen und mergen. Dann unter **Actions → Release → Run workflow** starten. Das Tag heißt `v<Version>`, der Titel ist frei. Für einen Zwischenstand „Vorabversion“ ankreuzen oder eine Version mit Buchstaben wählen (`0.14.1b1`), sie wird immer als Pre-release veröffentlicht.
