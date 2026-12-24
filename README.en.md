<p align="center"><a href="README.md"><img src="docs/images/flags/de.svg" height="14" alt=""> Deutsch</a> · <a href="README.en.md"><img src="docs/images/flags/gb.svg" height="14" alt=""> English</a> · <a href="README.fr.md"><img src="docs/images/flags/fr.svg" height="14" alt=""> Français</a></p>

<p align="center"><img src="custom_components/ha_hmip_thermostate/brand/icon.png" width="96" alt=""></p>

<h1 align="center">HA HMIP Thermostate</h1>

<p align="center"><b>Your heating follows the CCU week program, adapts to everyday life and tells you why.</b></p>

<p align="center">
<a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-HMIP-Thermostate&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open in the Marketplace (HACS)"></a>
</p>

<p align="center">
<img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom">
<img src="https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5.svg" alt="Home Assistant 2026.10+">
<img src="https://img.shields.io/badge/Languages-DE%20%C2%B7%20EN-F5A03A.svg" alt="German and English">
<img src="https://img.shields.io/github/license/themicro1/HA-HMIP-Thermostate" alt="License">
</p>

Home Assistant integration with its own cards for Homematic IP heating groups on a CCU or OpenCCU.

![House card: all rooms with current and target temperature, reason and valve opening](docs/images/hauskarte.png)

## What it is for

**The week program doesn't know your day.** The CCU heats by plan P1. It doesn't know whether anyone is home, whether a window is open or whether the solar panels have power to spare. And when a room is colder than expected, you can't see why.

**With HA HMIP Thermostate** the plan stays in the CCU. The integration puts deviations for presence, windows, solar power, vacation and cooling on top, writes the result to the thermostats and shows the reason for each room.

**Not everything has to be Homematic.** The plan comes from a Homematic IP heating group on the CCU. Everything else can come from any integration in Home Assistant: temperature and humidity sensors, window contacts, motorised windows, blinds, weather, persons and the energy management signal. Thermostats from other makers can be added too, as an additional panel that syncs target, mode and boost, see [Thermostats from other makers](#thermostats-from-other-makers).

## Principle

The integration decides and switches only what belongs to the heating itself: target temperatures, week programs, heating/cooling and the offset of the thermostats. For everything else, such as blinds, ventilation, dehumidifiers or windows, it only gives recommendations as entities on the room device. Someone else decides and switches, for example your own automation.

When you pick sensors, the integration only offers suitable ones: temperature and dew point in °C or °F (sensors for differences in K are refused), humidity in %, radiation in W/m², brightness in lx or W/m². Weather entities also work for the outdoor dew point and temperature.

The integration only writes to the thermostats in rooms where you turn on “Write to thermostats”. At first this is off everywhere, and it only displays.

## What it can do

**Heating**

- **Presence:** set back when everybody is away or at work and school, preheat on the way home
- **Vacation and guests:** fixed temperature by switch or calendar, guests count like residents
- **Public holidays:** every room runs its Sunday program, or on request that of a Saturday, or no other one at all
- **Windows:** contacts and motorised windows set the room back
- **Solar power and electricity price:** when the energy management says “warmer”, the rooms preheat in 1 K steps

**Cooling and humidity**

- **Cooling:** its own week program P4, never below dew point + 3 K, follows the floor heating actuator (FALMOT)
- **Humidity protection:** rooms that are too damp stay warm when it is drier outside

**Display and recommendations**

- **Blinds recommendation:** open, closed or shade, by sun, glazing and heat balance
- **Valves and sensors:** valve opening per room, mean of several sensors
- **Offset and panels:** adjust the offset of the control thermostat, sync panels outside the group
- **Climate entity per room:** the normal Home Assistant thermostat dialog, the HmIP thermostats are hidden

All features in detail are further down under [All features](#all-features).

## What it looks like

**Room card with a dial.** Blue up to the measured temperature, orange above it. The triangle outside is the target and can be dragged, the dark notch is the plan. A tap on “Automatic” chooses the mode, and everything that is limited in time shows how long it still lasts, with a button to go back. The border shows the reason (blue set back, orange raised, purple manual, turquoise window, red dashed fault), background and bar show how hard the room is heating or cooling. The compact card is half as high.

![Room cards with a dial and compact room cards](docs/images/raumkarte.png)

**Settings behind the gear.** For admins only. Defaults are dashed and in italics in the empty field, a room’s own values have a blue frame.

![Settings of a room as a popup](docs/images/raumkarte-einstellungen.png)

**Everything about one room.** The room view shows the calculation chain and the week program of the CCU. P1 (heating) and P4 (cooling) can be edited right there and saved to the CCU.

![Room view with calculation chain and week program P1](docs/images/raumansicht.png)

**Device page per room.** Every room is a device in Home Assistant. “Controls” holds the room’s thermostat, “Automatic” and the temperature raise. “Sensors” holds the reason, the target, the valve opening and the recommendations (ventilate, dehumidify, and blinds once windows are entered). “Configuration” holds the room’s switches, and “Diagnostic” holds the dew point.

<p align="center"><img src="docs/images/geraeteseite.png" width="560" alt="Device page of a room with controls, sensors, configuration and diagnostic"></p>

<sub>Screenshots from a demo installation with sample rooms, German UI.</sub>

## How it calculates

| Plan P1 from the CCU | Deviation | Result on the thermostat |
|:---:|:---:|:---:|
| **21.0 °C** | everybody away **−1.5 K** | **19.5 °C** |

Every room shows this chain. You always see which value applies and why, even when a group is set to manual on the device.

Possible deviations: presence, window open, energy management “warmer” (solar surplus or cheap electricity), vacation, guests, manual, party, humidity protection, cooling.

## Installation

**Requirements**

- Home Assistant 2026.10 or newer
- [Homematic(IP) Local for OpenCCU](https://github.com/sukramj/homematicip_local) for the week program
- Recommended: [Room Properties](https://github.com/themicro1/HA-Room-Properties) ([open in the Marketplace](https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-Room-Properties&category=integration)). Windows and heating type of the rooms are then kept in one place and stay in sync. If the integration is not installed, the setup points it out with a link; it works without it too.

**Through the Marketplace (formerly HACS)**

1. Make a backup of Home Assistant first.
2. Click the button, then **Download**:

   [![Open in the Marketplace (HACS)](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=themicro1&repository=HA-HMIP-Thermostate&category=integration)

   Without the button: Marketplace → ⋮ → **Custom repositories** → `https://github.com/themicro1/HA-HMIP-Thermostate`, type **Integration**.
3. Restart Home Assistant.

**Versions and pre-releases**

- As an update, Home Assistant only offers the published releases, for example 0.14.0.
- Intermediate states are published as pre-releases, for example 0.14.1b1. To test them, turn on the **Pre-release** switch of the repository in the Marketplace. The entity is disabled at first and has to be enabled. Turn it off again to get only the regular releases.
- A specific version, also going back to an older one: **Install another version** in the update dialog. Make a backup first.
- With the old HACS (up to Home Assistant 2026.10): open the repository → ⋮ → **Redownload** → **Show beta versions**.

**By hand:** copy the folder `custom_components/ha_hmip_thermostate` to `/config/custom_components/` and restart Home Assistant.

## Quick setup

1. Add the integration:

   [![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_hmip_thermostate)

   or **Settings → Devices & services → Add integration → HA HMIP Thermostate**.
2. Tick the persons and choose the heating groups. Each group becomes a room; name, area, sensors, control sensor and panels are filled in automatically.
3. Check and complete each room with **Change room** (gear on the room): sensors, persons, setbacks, windows.

   <img src="docs/images/screenshots/einrichtung-1-global.png" width="49%" alt="Step 1: global settings"> <img src="docs/images/screenshots/einrichtung-2-raeume.png" width="49%" alt="Step 2: heating groups become rooms">

   <img src="docs/images/screenshots/einrichtung-3-integration.png" width="70%" alt="The rooms under Devices & services, the gear opens “Change room”">

   <sub>Left the global settings, right the heating groups. Below the created rooms; the gear of each room opens “Change room”. Screenshots in German.</sub>
4. Put the card on a dashboard:

   ```yaml
   type: custom:hmip-thermostate-card
   ```

   For a single room: `type: custom:hmip-thermostate-room-card` with `area: <area>` and optionally `compact: true`.
5. Only when everything is right, turn on **Write to thermostats** in the rooms (gear on the room card or the room’s device page).

Optional: set up the [watchdog in the CCU](#watchdog-in-the-ccu), so the thermostats go back to their plan if Home Assistant fails.

> **Thermostats from other makers:** turn off their own timers, week programs or schedules on the device or in its app. Otherwise the device and the integration keep changing the target back and forth.

## Thermostats from other makers

The thermostat of a room is always a Homematic IP heating group of the CCU: the week program and the plan value come from it. Thermostats from other integrations (e.g. Zigbee, Tado, generic_thermostat) cannot join a Homematic IP group, but work as an **additional panel** of a room:

- Panel sync carries target, mode and boost both ways between the heating group and the thermostat.
- Week programs, the active profile and heating/cooling are only written to Homematic IP devices; a panel from another maker gets none of them.
- Turn off the thermostat’s own timers and week programs, otherwise the device and the sync keep changing the target back and forth.

## Tested with

- **OpenCCU** 3.89.14.20261121
- **Homematic(IP) Local for OpenCCU** 2.13.0
- Home Assistant 2026.12.2 (Home Assistant OS 18.4)

**Devices and gateways in our house** that the integration uses:

| Device | Count | Used for |
|---|---|---|
| OpenCCU on a Raspberry Pi with the RPI-RF-MOD radio module | 1 | central unit, week programs, direct links |
| HmIPW-DRAP (Wired Access Point) | 2 | gateway for the wired devices |
| HmIP-HAP2 (Access Point) | 1 | additional radio access point |
| HmIP-HEATING (heating group in the CCU) | 16 | one room per group: plan P1, P2/P3 from the integration, P4 cooling, targets |
| HmIPW-WTH (wall thermostat, wired) | 16 | control thermostat and panel, temperature and humidity, offset |
| HmIPW-STHD (wall thermostat with display, wired) | 2 | control thermostat in small rooms |
| HmIP-STHD, HmIP-WTH-2 (radio) | 1 each | control thermostat, panel sync (test room) |
| HmIP-eTRV (radiator thermostat) | 1 | test device for valve opening and several temperature sensors |
| HmIPW-FALMOT-C12 (floor heating actuator) | 2 | valve opening per channel, heating/cooling per room |
| HmIP-SWDO-I, HmIP-SWDM-B2, HmIP-SWDO (window contacts) | 6 | setback with an open window, windows for the blinds recommendation |
| HmIPW-DRBL4 (blind actuator, wired) | 5 | window blinds for the blinds recommendation |
| VELUX roof windows with external roller shutter, via Netatmo gateway (HomeKit) | 2 | blinds recommendation for roof windows with 26° tilt |
| Ventilation nodes (self-built, ESPHome) | 5 | extra sensors for room temperature and humidity |
| Met.no (weather) | 1 | outdoor dew point, cloud cover |

## Status

Version 0.16.1. The integration calculates, displays and writes to the thermostats. **Cooling has so far only been checked in the automated tests**, not on real thermostats, see [Cooling](#cooling).

---

# Detailed description

The names of switches, entities and setup pages are given here as they appear in the English user interface.

## All features

- Read the week program from the CCU, determine the plan value and the next change
- Reason per room, even when a group is set to manual
- Presence: setback at work/school and when everybody is away, fixed temperature when “far away”, preheating after leaving the work or school zone
- Vacation as a fixed temperature through a switch or a calendar
- Guests: while an entry in the guest calendar runs, guests in the marked rooms count like persons at home
- Public holidays from one or more calendars run like a Sunday, can be changed per room, see [Public holidays](#public-holidays)
- Windows from other sources: window contacts (`binary_sensor`) or motorised windows (`cover`, open from position > 0)
- Detect manual changes on the thermostat, with a selectable end, and party mode
- Temperature raise when the energy management says “warmer” (solar surplus or cheap electricity, one common signal): per room never, always or daytime only, as a fixed raise or in 1 K steps up to a maximum. The next step only comes when half of the raised rooms have reached their target.
- Cooling with its own week program P4, never below dew point + 3 K, can be turned off per room (**not yet tested on the devices**, see [Cooling](#cooling))
- Humidity protection: damp, cool rooms stay at least 18 °C warm when the air outside is drier. Airing and dehumidifying are only recommended (binary sensors per room)
- Write the offset of the control thermostat if you turn it on per room
- Blinds recommendation per room: open, closed or shade, with a reason (recommendation only)
- Binary sensor “Heat pump: raise wanted” while a raised room has not yet reached its target
- Calculate profiles P2 (work/school) and P3 (everybody away) from P1
- Room temperature, humidity and worst dew point from several sensors
- Offset suggestion for the control sensor (display only)
- Valve opening per room from heating group, floor heating actuator (FALMOT) and radiator thermostats (display only), see [Valve opening](#valve-opening)
- Sync of panels (thermostats outside the group) in both directions: target, mode and boost, off at first
- Cards for the whole house and for one room, coloured by deviation and heating power, see [Cards](#cards)
- Mode right on the room card: automatic, heating, cooling, off, warmer, colder, away, party and vacation with from and until, showing the time left and a button to go back
- Shows which user or which device made a manual change
- Change the room’s settings right on the card (admins only)
- History of target, actual and valve opening as a popup when the room card is clicked
- Edit the week programs P1 and P4 right in the room card, fill P4 from P1 with a chosen difference
- German and English

Zones, values and times are under **Configure**, deviations per room under “Change room”.

## Setup in detail

1. **Settings → Devices & services → Add integration → HA HMIP Thermostate.** Tick the persons, choose the heating groups. Each group becomes a room; name, control sensor and panels are assigned automatically. If several thermostats in a group measure the temperature (several radiator thermostats, or a wall thermostat and radiator thermostats), all of them are added as temperature sensors with “mean”. Single ones can be removed under “Change room”. For rooms that existed before, a notice appears under **Settings → Repairs** instead, where you can take over the thermostats or keep the value of the group.

   **Prefilled:** area, temperature and humidity sensors and window contacts are already filled in when a room is created. When you change a room, empty fields are only filled if the switch **Fill in sensors and contacts automatically** under “Controller and sensors” is on (default: off). Window contacts that are directly linked in the CCU to a thermostat of the room are not added, they set the room back there by themselves. The “Windows” page shows them. Added are the heating group (or its thermostats) and other sensors in the room’s area that measure the room air. Not suggested are dew point, heat or comfort index, target and outdoor values, inside/outside sensors of fans, differences (K) and calculated sensors (e.g. Thermal Comfort, Statistics). Simply remove what doesn’t fit.

   **Changes** (only with “fill in automatically”): if a sensor or window contact is added to the area, or one that was added disappears, a notice appears under **Settings → Repairs**. There you take it over or remove it. What you deselect is not offered again.
2. Check the assignment of each room under “Change room”, add sensors and persons.

   **Change room** (gear on the room) opens a menu:
   - **Everything, page by page**: all the following pages one after another. A new room always goes through this.
   - **General**: name, code, heating group or thermostat, heating type, area, min/max (prefilled from the thermostat).
   - **Controller and sensors**: control sensor, panels, temperature and humidity sensors and how they are combined.
   - **Presence and setback**: persons, guests, setbacks, far away, vacation, delay (in minutes) and temperature with an open window.
   - **Raise and comfort**: raises and humidity limits.
   - **Windows**: window contacts, then the windows for the blinds recommendation.
   - **Save**: only then do the changes apply.

   <details>
   <summary>Pictures: “Change room” and its pages (German UI)</summary>

   <img src="docs/images/screenshots/raum-0-menue.png" width="32%" alt="“Change room” menu"> <img src="docs/images/screenshots/raum-1-allgemeines.png" width="32%" alt="General"> <img src="docs/images/screenshots/raum-2-fuehler.png" width="32%" alt="Controller and sensors">

   <img src="docs/images/screenshots/raum-3-anwesenheit.png" width="32%" alt="Presence and setback"> <img src="docs/images/screenshots/raum-4-komfort.png" width="32%" alt="Raise and comfort"> <img src="docs/images/screenshots/raum-5-kuehlen.png" width="32%" alt="Cooling">

   <img src="docs/images/screenshots/raum-6-fenster.png" width="32%" alt="Windows">

   </details>

3. Put the card on a dashboard:

```yaml
type: custom:hmip-thermostate-card
```

Optional: `title: My title`. If the card is not found, clear the browser cache.

### Card for one room

Shows one room with its dial, mode and settings, see [Room card](#room-card). When adding a card, choose “HA HMIP Thermostate: room” and set the area, or in YAML:

```yaml
type: custom:hmip-thermostate-room-card
area: e_esszimmer
```

| Option | Meaning |
|---|---|
| `area` | Area. For an open-plan room any of its areas fits. |
| `compact: true` | Compact card: half the height, no dial, the mode only as a symbol. |
| `room` | Instead of `area`: name or code of the room, if an area has several rooms. |

Both cards are made for 8 of 12 columns (`grid_options: {columns: 8}`). In a section of double width (`column_span: 2`), three of them fit side by side.

## Public holidays

On a public holiday every room runs its Sunday program, also for the setbacks P2 and P3, and for P4 while cooling. The card shows the reason, e.g. “Christmas Day, Sunday schedule”.

1. Add the integration **Holiday** in Home Assistant and choose country and region. It creates a calendar.
2. In HA HMIP Thermostate, under **Configure**, choose this calendar as **Holiday calendar**. Several are possible, e.g. one of your own for other days off.
3. If you like, turn on **Treat Christmas Eve and New Year's Eve like public holidays** there (default: off). It applies to the whole day and works without a calendar.

Only all-day events count, but all of them. So a calendar with birthdays is not suitable.

**Per room** you choose “like Sunday” (default), “like Saturday” or “ignore”, on the card under Settings → Presence and setback or through “Change room”. A Sunday always stays a Sunday.

Vacation, absence, open windows and changes by hand take precedence as always. P1 in the CCU stays unchanged: on that day the integration only writes targets, and only in rooms with “Write to thermostats”. When the CCU switches by the program of the weekday, the integration corrects the value a few seconds later. If Home Assistant fails, the normal program of the weekday runs.

The calendars are read for the next 10 days, every hour and when they change, so the next change is right across midnight as well. The house card shows the next holiday within that time.

## Raise in steps

Under “Change room”, enter a maximum at “Raise in 1 K steps up to”, for example 23 °C. Without an entry, the fixed raise applies. When the energy management says “warmer”, all rooms with steps start at +1 K. When at least half of these rooms have reached their target, +2 K follows, and so on, until every room is at its maximum. When the energy management no longer says “warmer”, it goes back to 0. The step survives a restart.

## Cooling

> ⚠️ **Not yet tested:** switching to cooling and cooling itself have so far only been checked in the automated tests, not on real thermostats. Whether the devices accept HEATING_COOLING and ACTIVE_PROFILE as expected will only show in the next cooling season. Until then, please watch closely the first time it cools, or turn off the “Cooling” switch in the rooms.

Whether a room heats or cools is decided per room (Change room → Cooling):

- **FALMOT:** if the room’s thermostats are linked to a floor heating actuator (HmIPW-FALMOT), the room follows its “operating mode”. The integration reads the assignment from the direct links in the CCU (at start and every 6 hours, read only). Two FALMOTs can be in different modes. Here the CCU itself switches to cooling and P4, the integration writes nothing for it.
- **Without FALMOT, “group”:** as before, the entity under **Configure** (“Heating / cooling”).
- **Without FALMOT, “alone”:** an entity of the room’s own (state cooling, cool, kühlen or on means cooling).
- **Cooling off** (under General): the room never cools, the “Cooling” page disappears.

When cooling:

- **The base value is P4.** You maintain P4 in the CCU or in the room card like P1. To start, the action `ha_hmip_thermostate.fill_cooling_profile` (or “P1 → P4 with difference …” in the room card) fills P4 with P1 plus a difference (default 2 K), in the group and in the panels. After that P4 is left alone, only the panels get changes of the group.
- **Switching (without FALMOT):** in rooms with “Write to thermostats”, the integration sets the group and the panels to cooling (parameter HEATING_COOLING) and activates P4. Back to heating accordingly.
- **Lower limit:** dew point in the room + 3 K (can be changed under **Configure**).
- **Mirrored:** absence raises by the setback values, the energy management signal lowers (fixed or in steps, down to the dew point limit). Window open, vacation and “far away” practically turn cooling off (as warm as allowed).
- Rooms with the “Cooling” switch off stay on heating and show “Cooling off”.

## Humidity

From which relative humidity a room counts as too damp (default 65 %) and how warm it then stays at least (default 18 °C) is set under **Configure**, per room also differently. The minimum temperature applies when heating, also during absence, but only when the room is colder than 20 °C (adjustable) **and** the outdoor dew point is lower than in the room. Otherwise heating against the humidity does nothing. It does not apply with an open window.

**Outdoor dew point:** under **Configure** you choose a dew point sensor or a weather entity (`weather.*`). With a weather entity its attribute `dew_point` is used (Met.no provides it), otherwise the dew point is calculated from temperature and humidity. If you choose nothing, the integration automatically takes the first weather entity with a dew point, normally the Met.no one that comes with every Home Assistant. A sensor on site is more accurate than the weather service’s model value. Without a sensor or a suitable weather entity, minimum temperature and airing stay off.

For ventilation, dehumidifiers and windows there are only **recommendations** per room, as binary sensors on the room device:

- **Dehumidifying recommended** is on while the room is too damp, and goes off when the humidity is 5 % below the limit.
- **Airing recommended** likewise, but only when the outdoor dew point is lower than in the room.

Attributes: humidity, limit and whether it is drier outside. What follows from that is up to your own automation.

## Valve opening

How far the valves of a room are open is read from three sources, which can differ:

- **Heating group:** sensor “Valve opening” of the group in Homematic IP Local.
- **Floor heating actuator (HmIPW-FALMOT):** “Level” per channel. Which channels belong to the room is in the direct links of the CCU (channel → thermostat), read at start and every 6 hours, read only.
- **Radiator thermostat (eTRV):** sensor “Valve opening” of the device.

Shown is:

- **One valve device** in the room (one FALMOT with one or more channels, or one TRV): only the highest value, in the header of the room view and on the tile. If the FALMOT has several channels for the room, they are listed under “Sensors and dew point”.
- **Several valve devices** (e.g. FALMOT and TRV, or two TRVs): “Valve (max.)” in the header, and under “Sensors and dew point” each source on its own with group, device and channels.

In addition, each room has the sensor **Valve opening** (highest value, attribute `sources` with all sources).

Homematic IP Local creates the valve sensors of groups and TRVs **disabled**. If the integration finds disabled valve sensors in the room that would deliver values, the card names them under “Sensors and dew point”, even if other sources deliver values, so you can enable them there. A group’s sensor only counts if the room has a radiator thermostat; with a FALMOT alone the group delivers no value. After enabling, the values appear without reloading the integration.

## Climate entity per room

Each room has its own climate entity on its device “HMIP <room>”. Tapping it opens the Home Assistant thermostat dialog with ring, target − / + and mode.

- **Current:** temperature and humidity from the room’s sensors, as on the card.
- **Target:** what the integration wants for the room. If it does not write in the room, the target of the heating group.
- **Heating/cooling/idle:** from the valve opening, without a valve value from the group.
- **Change target:** like a manual change on the card, with the same end conditions (hours, switch point, absence). If the integration may not write in the room, the value goes directly to the heating group, as in the HmIP app.
- **Modes:** *Auto* = plan, a manual change or party ends. *Heat* (when cooling *Cool*) holds the current target. *Off* turns the heating group off.
- **Preset:** only *Boost*, passed on to the group. The integration switches the week programs itself.
- Attributes: `reason`, `until`, `device_target` (target on the group), `writing`.

**Hide HmIP thermostats** (switch, on at first): heating groups and thermostats of the rooms are hidden in Home Assistant (not in the automatic area dashboard) and no longer offered to Assist, Alexa and Google. So each area has only the room’s climate entity. Only what the integration itself changed is changed: a thermostat you hid or did not expose yourself stays that way. Switch off or removing the integration undoes everything. The integration itself keeps reading and writing the thermostats.

## Writing the offset

The offset suggestion (room sensors against the control thermostat, median over 30 minutes) is written when you turn on **Write offset** in the room. Rules:

- only in 0.5 K steps, in the range −3.5 to +3.5 K
- at most every 6 hours and only with at least 0.5 K difference
- not if the sensors vary by more than 1.5 K within the 30 minutes (cooking, sun)
- written is `TEMPERATURE_OFFSET` in the MASTER parameter set, channel 1. The integration first checks that the parameter exists.
- At the limit a notice appears: the sensor is then probably placed badly.

The switch is off at first, so existing offsets (e.g. E 2 +1.5 K) are not overwritten without asking.

## Blinds recommendation

For rooms where you enter **windows**, there is the sensor “Blinds recommendation” with `open`, `closed` or `shade` and a reason. It is only a recommendation, your blinds automation decides itself.

- You enter windows under **Change room → Windows**: first the window contacts, then for each window name, contacts and blinds (several contacts per window, e.g. tilted and open, and one blind for several windows are possible), direction (north 0°, east 90°, south 180°, west 270°), tilt (90° vertical, less for roof windows, e.g. 35°) and glazing. A new window gets the glazing chosen last. Windows can also be removed there. Only enter windows with blinds: the window list is only used for the blinds recommendation, the heating does not use it. Windows without blinds need not be added; for the setback with an open window their contact is enough. For basement windows, built-over or permanently shaded windows, turn off “The sun reaches the window”: then only the heat loss counts, and the recommendation is “close the blind when cold”.
- **Suggest windows:** if there are window contacts or blinds in the room’s area, the dialog suggests windows from them. Typical words are removed from the names (blind, shutter, contact, sensor, open, tilted, control …, also in German, French, Dutch, Italian and Spanish), as well as room name, area and room code. Contact and blind of the same window are combined into one suggestion, even if the names are only similar (“Terrace” and “Terrace door”). Windows already entered are not suggested again. Your own words to remove are entered under **Configure**, several separated by commas (e.g. `Drive, Somfy, GF`).
- Each window can have a name. The sensor is then called “Blinds recommendation <name>”.
- Rooms whose directions are still entered as text (`180, 225/35`) keep calculating as before. The next time you edit the windows, the text becomes the list.
- Whether the sun shines on a window follows from the sun’s height and direction (`sun.sun`) and the window’s orientation.
- Under **Configure** you can choose a radiation sensor (e.g. `sensor.current_weather_solar_radiation`). Below 200 W/m² (adjustable) the sun does not count.

| Situation | Recommendation |
|---|---|
| Night, or darker than the dark threshold | closed |
| Room needs heat, sun or skylight bring more than the window loses | open |
| Room needs heat, window loses more | closed (by day or when bright only once it loses at least 20 W/m² more) |
| Sun on the window, room at least 0.5 K above target, or cooling | shade |
| No sun, room warm enough | open |

**Per window and for the room:** with several windows there is also a sensor per window (“Blinds recommendation window 1 (180)”). The room sensor sums up: shade as soon as one window needs it, open as soon as one brings more than it loses, closed only when all are closed.

**Weighting and hysteresis:**

- At night or darker than “dark below” (default 10 W/m²) rather closed, by day or brighter than “bright above” (default 60 W/m²) rather open. Brightness comes from a sensor of its own (e.g. lux, then set the thresholds in lux) or from the radiation sensor. Between the two thresholds it stays as it was.
- A change based on the heat balance needs a 5 W/m² margin.
- A new recommendation is only shown once it has applied for 15 minutes. The attribute “Changes soon to” shows it before that.

**Heat balance per m² of window:** the area cancels out, the frame is neglected. Gain = sun on the window × g-value, loss = U-value × (inside − outside). Direct sun is estimated from the horizontally measured radiation, the sun’s height and the angle of incidence (at most 900 W/m²). With clouds or no sun on the window, only the skylight counts (vertical windows see half the sky). You choose the glazing per window; under **Configure** is the default for windows without their own setting:

| Window | U-value | g-value |
|---|---|---|
| Single glazing | 5.8 | 0.85 |
| Box or coupled window | 2.5 | 0.75 |
| Old double glazing (before about 1995) | 2.8 | 0.75 |
| Double low-E glazing (default) | 1.1 | 0.60 |
| Triple low-E glazing | 0.6 | 0.50 |
| Solar control glazing, double | 1.1 | 0.35 |
| Solar control glazing, triple | 0.6 | 0.30 |

With a clear sky, the glass also radiates heat against the cold sky, with clouds or fog hardly. For this up to 0.5 W/m²K are added to the U-value, weighted by the part of the sky the window sees (lying flat all of it, vertical half, roof windows in between) and by the clear part of the sky. Cloud cover comes from the weather entity (`cloud_coverage`, e.g. Met.no), without it 50 % is assumed. A warm edge spacer only acts at the edge of the glass and changes the balance by about 0.1 W/m²K, it is not taken into account separately.

The outdoor temperature comes from a sensor or a weather entity, without a choice from the first weather entity (e.g. Met.no). Without radiation or outdoor temperature the simple rule applies: sun on the window means open. Daylight is not rated, only heat. Gain and loss are attributes of the sensor.

### Windows and heating type from Room Properties

If the integration [Room Properties](https://github.com/themicro1/HA-Room-Properties) is set up and loaded, the windows of a room come from there, from all areas of the room: its area and the **more areas** (Change room → General, e.g. kitchen, dining and living of an open plan room). The window dialog then only shows them, noting "Managed in Room Properties". Changes arrive at once and the blinds recommendation is calculated again; if the number or the names of the windows change, the integration reloads. The **heating type** comes from there too; the field is then missing under “General”, the own value stays stored.

The setup, the global settings and the window dialog show whether Room Properties is missing (with a link to install it), only needs to be set up, or is already used. Room Properties 0.2.0 or newer is needed; an older version is pointed out. If its interface changes later, a warning is logged at the start and then once a day. If it no longer fits this version, the windows last received and the own heating type apply until you update HA HMIP Thermostate.

From 0.3.0 on, Room Properties takes clear new windows by itself if that is switched on there (default). All others are only suggestions at first; take them in its panel under **Suggestions**. As long as a room has no windows there, or windows are switched off there, its own list applies and can be changed here.

If you name a window in Room Properties, the own window list of the room takes the name over by itself. The window is recognised by shared contacts and blinds, without those by direction and tilt; if that is ambiguous, the name stays as it was.

Otherwise the own window list stays as it is. It is used again as soon as Room Properties is no longer set up. While it is set up but not loaded yet (e.g. during the start), the windows last received are used. If Room Properties is removed, a repair offers to take these windows over into the rooms; they are only overwritten when you confirm.

## Actions

`set_override`, `clear_override`, `start_party` and `stop_party`, each with the room’s device. `export_watchdog_script` returns the program for the watchdog in the CCU.

## Cards

**Marking:** every room tile, the room card and the header of the room view are subtly marked.

| Border | Meaning |
|---|---|
| inconspicuous | target as in the plan |
| blue | set back (work/school, everybody away, far away, vacation …) |
| orange | raised (energy management warmer, preheating, humidity protection …) |
| purple | manual, overridden or party |
| turquoise | window open |
| red dashed | fault: no values, no week program, off on the device |

Set back and raised compare target and plan, when cooling with P4.

| Background | Meaning |
|---|---|
| strong orange | heating hard: valve from 60 % |
| light orange | heating: valve from 5 % |
| neutral | idle |
| light blue | cooling: valve from 5 % |
| strong blue | cooling hard: valve from 60 % |

Without a valve value, the gap between room temperature and target counts: from 0.3 K “heating” (or “cooling”), from 1.5 K “hard”. The state is also written as text on the card, and a bar at the bottom shows the highest valve value.

### Room card

![Choosing the mode on the room card](docs/images/raumkarte-modus.png)

**Change the target:** with − and +, by dragging the triangle or with the arrow keys. This is a manual change with the room’s end conditions. − and + are sent 1.5 seconds after the last tap. If you put the target on the value of the automatic, the automatic applies again.

**Mode:** a tap on “Automatic”, on the compact card on the symbol.

| Mode | Effect | End |
|---|---|---|
| Automatic | plan, presence, energy management and everything else | – |
| Heating, Cooling | holds the target, without the plan. Only what the system is doing at the moment is possible. | until revoked, or when the system changes between heating and cooling |
| Off | switches the heating group off | until revoked |
| Warmer, Colder | +2 K or −2 K | after 3 hours, earlier at the next switch point of the plan |
| Away | the “everybody away” setback at once, without a delay | as soon as somebody of this room comes or goes. Without persons until revoked |
| Party | its own temperature | after the chosen duration |
| Vacation | vacation temperature, for the whole house or only this room | from and until with a time, also in advance |

**Time left and back:** as long as something is limited in time, the card shows how long it still lasts. The arrow in the ring ends it at once. It goes back one step: if you changed the target during a party, you are back at the party. During a vacation of the whole house it only frees this room. A vacation by the switch or the calendar is ended only by these.

**Details (diamond):** apparent temperature, dew point, absolute humidity, the calculation chain, the last changes by hand, persons, windows and the blinds recommendation. Changes show the Home Assistant user or the device. If only the heating group reports the change, the group is named.

**Settings (gear, admins only):** week program, how long manual changes last, heating type, limits, offset, “Presence and setback” (without persons), “Raise and comfort” and the room’s switches. Empty fields show the default dashed and in italics, own values have a blue frame, and × resets them. Sensors, windows and persons stay under “Change room”. In the room view, too, only admins can change the week program, switches and settings.

**History:** A click on a free spot of the room card or on the head of the room view opens a popup with target, actual temperature and valve opening of the last 24 hours, 3 or 7 days. The temperature in °C is on the left, the valve opening in % on the right. Mouse, finger or arrow keys read the values at any point in time. In the house card a click on a tile still opens the room view, which has the “History” button.

![Popup with the history of target, actual temperature and valve opening](docs/images/verlauf.png)

The values come from the recorder of Home Assistant, from the room’s sensors for target and valve opening. The history therefore only goes back as far as Home Assistant records (normally 10 days). If the sensors are excluded from recording or disabled, their line is missing. “Target” is the value calculated by the integration, as on the card.

**Editing the week program:** under “Schedule”, tap a day. For each period you can change the end (5-minute grid) and the temperature, split or delete periods (at most 13 per day) and copy the day to other days. “Save to the CCU” writes the whole week program to the group and its panels, even if “Write to thermostats” is off: it is an explicit change by you. P2 and P3 are then recalculated by the integration as usual. In rooms with the “Cooling” switch there are the tabs P1 and P4 and the button **P1 → P4 with difference …**: choose the difference in 0.5 K steps, look at the preview for today, then “Overwrite P4”. Every save is a lot of radio traffic (duty cycle), so only save deliberately.

**Device page in Home Assistant:** rarely used switches are under “Configuration”, the dew point under “Diagnostic”. Both are collapsed on the device page and do not appear as tiles in the automatic area dashboard. At the front stay Automatic, Temperature raise, Target, Reason, Valve opening and the recommendations.

## Switches

| Switch | At first | Meaning |
|---|---|---|
| Active | on | main switch |
| Display only | on | nothing is written |
| Vacation | off | all rooms get the vacation temperature |
| Automatic (per room) | on | the room takes part |
| Consider absence (per room) | on | off: the room is not set back when people are away. A single setback is turned off with 0 K. |
| Cooling (per room) | on | the room takes part when cooling |
| Humidity protection (per room) | on | minimum temperature and devices against humidity |
| Write offset (per room, only with a control thermostat) | off | writes the offset suggestion to the control thermostat |
| Hide HmIP thermostats | on | hide the rooms’ groups and thermostats and don’t offer them to voice assistants, undone with off |
| Watchdog heartbeat | off | tells the CCU every 2 minutes that Home Assistant is running |
| Write to thermostats (per room) | off | write profiles, active profile and targets of the room |
| Panel sync (per room) | off | sync target, mode and boost between group and panels |

The sync only writes when “Display only” is off and Active, Automatic and Panel sync are on. Disable your own automation for the same job first, otherwise both write.

## What is written

Only for rooms with “Write to thermostats”, while Active and Automatic are on, “Display only” is off and it is heating.

1. **Week programs.** P1 stays your normal program and is only read. P2 (work/school) and P3 (everybody away) are calculated from it and written to the group; the panels also get P1 of the group. Only Homematic IP thermostats get week programs. Writing only happens when something changed. Don’t edit P2 and P3 in the CCU, they get overwritten.
2. **Active profile.** P1, P2 or P3 depending on presence, in the group and the panels.
3. **Back to automatic** when a manual change or the party is over.
4. **Short-term targets** for everything that is not a profile: override, party, window, vacation, far away, preheating and raise. HmIP holds such a value until the next switch point, after which the integration sets it again. Shortly before a switch point it waits, so as not to get ahead of the CCU.

Each value is written at most every 20 seconds (a newer change follows afterwards) and only from 0.5 K difference. The integration’s own changes don’t count as a manual override. When cooling, the integration writes nothing. On a public holiday the CCU still switches like on the weekday; after each switch the integration sets the target of the holiday.

## Watchdog in the CCU

If Home Assistant fails, setbacks or short-term targets would stay in place. The watchdog then puts all groups and panels on P1 and automatic.

1. Create two system variables in the CCU: `HMIP_Thermostate_Heartbeat` (number) and `HMIP_Thermostate_Watchdog` (boolean).
2. In Home Assistant under Developer tools → Actions, run `ha_hmip_thermostate.export_watchdog_script` and copy the script.
3. In the CCU, create a program: condition time control every minute, action “script” with the copied text.
4. In Home Assistant, turn on the switch “Watchdog heartbeat”.

Without a heartbeat the watchdog acts after 10 minutes (can be changed under **Configure**, then create the script again). When Home Assistant is back, a notice appears and the integration restores the right state. If the system variables are missing or the heartbeat fails, Home Assistant reports “Watchdog not working”.

## Translations

The texts of the user interface are in `translations/<language>.json`, the texts of the card at the top of `www/hmip-thermostate-card.js`. For a new language, add to both. Missing texts appear in English.

## Development

```
pip install -r requirements_test.txt
python -m pytest tests
```

The calculation chain lives in `core/` without any Home Assistant dependency.

**Making a release:** raise the version in `manifest.json` and `const.py` and merge. Then start **Actions → Release → Run workflow**. The tag is `v<version>`, the title is free. For an intermediate state tick "pre-release" or use a version with letters (`0.14.1b1`); it is always published as a pre-release.
