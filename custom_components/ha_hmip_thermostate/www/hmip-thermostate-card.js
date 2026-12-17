/* HA HMIP Thermostate – Lovelace cards. No build step, no dependencies. */

const TYPE = "hmip-thermostate-card";
const ROOM_TYPE = "hmip-thermostate-room-card";
const DOMAIN = "ha_hmip_thermostate";
const COMMAND = `${DOMAIN}/subscribe`;

/* To add a language, copy one block. Missing texts fall back to English. */
const TEXTS = {
  en: {
    title: "HMIP Thermostats",
    rooms: "{n} rooms · CCU schedule + deviations",
    loading: "Loading …",
    error: "The HA HMIP Thermostate integration is not available.",
    mode_heating: "Mode: heating",
    mode_cooling: "Mode: cooling",
    display_only: "Display only – writes nothing",
    inactive: "Switched off",
    externals: "External switches",
    ext_mode: "Heating / cooling",
    ext_surplus: "Energy management: warmer",
    on: "on",
    off: "off",
    heating: "heating",
    cooling: "cooling",
    unknown: "unknown",
    home: "home",
    not_home: "away",
    persons: "Persons",
    no_floor: "Other rooms",
    actual: "Actual",
    target: "Target",
    device_target: "Set at the device",
    humidity_dew: "Humidity · dew point",
    back: "All rooms",
    less: "Less",
    choose_area: "Please choose an area in the card settings.",
    no_room: "No room is set up in this area.",
    conf_area: "Area",
    conf_compact: "Compact, details on tap",
    reason_plan: "Schedule {plan}",
    reason_manual: "Schedule {plan} · manual at the device {device}",
    reason_off: "Switched off at the device",
    reason_plan_missing: "No readable schedule",
    reason_no_data: "Group reports no values",
    tag_plan: "Schedule",
    tag_manual: "manual",
    tag_off: "off",
    tag_no_data: "no data",
    tag_plan_missing: "no schedule",
    tag_panels: "+{n} panels",
    tag_panels_one: "+1 panel",
    group: "Group",
    control: "control sensor",
    panels: "Panels",
    underfloor: "Underfloor heating (slow)",
    radiator: "Radiator",
    split: "Split unit",
    automatic_on: "Automatic on",
    automatic_off: "Automatic off",
    sync_on: "Panel sync on",
    sync_off: "Panel sync off",
    why: "Why {t}?",
    why_none: "Why no target?",
    step_plan: "Schedule {p}",
    step_override: "Override",
    step_party: "Party",
    step_window: "Window",
    step_vacation: "Vacation",
    step_presence: "Presence",
    step_guests: "Guests",
    step_surplus: "EMS: warmer",
    step_limits: "Limits",
    step_result: "Result",
    step_later: "not yet",
    limits_ok: "{min} – {max}",
    limits_min: "at least {min}",
    limits_max: "at most {max}",
    later_note: "Steps marked “not yet” follow in later stages.",
    manual_note: "The group is in manual mode, so the CCU does not follow the schedule. {t} is set at the device.",
    schedule: "Schedule (from the CCU) · profile {p}",
    next: "Next change: {d} to {t}",
    no_next: "No change in the week",
    no_schedule: "This thermostat provides no readable schedule.",
    room_persons: "Presence – who counts for this room?",
    sensors: "Sensors",
    temperature: "Temperature",
    humidity: "Humidity",
    mean: "mean",
    min: "minimum",
    max: "maximum",
    worst_dew: "Dew point – worst case",
    worst_from: "from {a} + {b}",
    absolute: "absolute humidity {v} g/m³",
    offset: "Offset suggestion",
    offset_text: "{name}: offset from {a} to {b}. The target does not change.",
    offset_fine: "{name}: the offset {a} fits.",
    offset_limit: "Limit reached – the sensor is probably badly placed.",
    offset_wait: "Needs about 30 minutes of measured values.",
    offset_hint: "Suggestion only, nothing is written.",
    reason_override: "Manual {value} until {until}",
    reason_override_absence: "Manual {value} until absence",
    reason_override_open: "Manual {value} until revoked",
    reason_party: "Party {value} until {until}",
    reason_window: "Window open {value}",
    reason_vacation: "Vacation {value}",
    reason_presence_work: "Schedule {plan} · work/school {value}",
    reason_presence_away: "Schedule {plan} · everybody away {value}",
    reason_presence_preheat: "Schedule {plan} · preheating {value}",
    reason_presence_far: "Everybody far away {value}",
    tag_override: "manual",
    tag_override_absence: "manual",
    tag_override_open: "manual",
    tag_party: "party",
    tag_window: "window",
    tag_vacation: "vacation",
    tag_presence_work: "work/school",
    tag_presence_away: "away",
    tag_presence_preheat: "preheating",
    tag_presence_far: "far away",
    vacation: "Vacation",
    writing_on: "Writes to the thermostats",
    writing_off: "Display only",
    writes_note: "Is written to the thermostats.",
    active_profile: "active: {p}",
    profiles_written: "Written to the CCU whenever P1 or a setback changes. Do not edit them in the CCU, changes are overwritten.",
    fold_schedule: "Schedule · profile {p}",
    fold_manual: "Manual and party",
    fold_sensors: "Sensors and dew point",
    fold_presence: "Persons and windows",
    fold_more: "Profiles and assignment",
    inactive_now: "nothing active",
    absence_off: "Absence is not considered in this room.",
    dew: "Dew point",
    valve: "Valve",
    valve_max: "Valve (max.)",
    valves: "Valve opening",
    valve_group: "Group",
    valve_falmot: "Floor heating actuator",
    valve_trv: "Radiator thermostat",
    valve_channel: "Channel {c}",
    valve_disabled: "The valve sensor is disabled in Homematic IP Local: {names}. Enable it there to see the opening.",
    absolute_label: "Absolute humidity",
    limits_label: "Limits",
    heating: "Heating",
    raise_info: "When the energy management reports “warmer”",
    reason_surplus: "Schedule {plan} · EMS warmer {value}",
    reason_surplus_stage: "Schedule {plan} · EMS warmer, step {stage}",
    tag_surplus_stage: "EMS warmer",
    ext_stage: "Step {stage}, {reached} of {raised} rooms at target",
    ext_vacation_calendar: "Vacation calendar",
    ext_guests_calendar: "Guest calendar",
    reason_cooling_off: "Cooling off",
    reason_window_cooling: "Window open, cooling off",
    reason_vacation_cooling: "Vacation, cooling off",
    reason_presence_far_cooling: "Far away, cooling off",
    tag_cooling_off: "no cooling",
    tag_window_cooling: "window",
    tag_vacation_cooling: "vacation",
    tag_presence_far_cooling: "far away",
    cooling_room: "Cooling",
    shading_open: "Blinds: open",
    shading_closed: "Blinds: closed",
    shading_shade: "Blinds: shade",
    step_humidity: "Humidity",
    reason_humidity: "Too damp, at least {value}",
    tag_humidity: "damp",
    offset_hint_write: "The integration writes it, at most every 6 hours.",
    humidity_advice: "Too damp: recommendation",
    advice_ventilate: "Airing helps, the air outside is drier.",
    advice_no_airing: "Airing does not help, the air outside is not drier.",
    advice_dehumidify: "Dehumidifying helps.",
    guests_here: "Guests",
    tag_surplus: "EMS warmer",
    raise: "Temperature raise",
    raise_hint: "When the energy management reports “warmer”, the room may get warmer:",
    raise_off: "never",
    raise_always: "always",
    raise_day: "daytime only",
    override: "Manual override",
    override_hint: "A change at the thermostat also applies until the first checked condition. With none it applies until revoked.",
    cond_hours: "for",
    hours_unit: "hours",
    cond_switch_point: "until the next change in the schedule",
    cond_absence: "until the next absence",
    party: "Party mode",
    until: "until",
    start: "Start",
    stop: "Stop",
    calc_only: "Only calculated for now, nothing changes at the thermostat.",
    failed: "That did not work. Please try again.",
    profiles: "Generated profiles",
    profile_work: "Work/school",
    profile_away: "everybody away",
    profile_line: "Schedule {d} · today {low} to {high}",
    profiles_note: "Only calculated, not stored in the CCU yet.",
    windows: "Windows",
    window_on: "open",
    window_off: "closed",
  },
  de: {
    title: "HMIP Thermostate",
    rooms: "{n} Räume · CCU-Wochenprogramm + Abweichungen",
    loading: "Lädt …",
    error: "Die Integration HA HMIP Thermostate ist nicht erreichbar.",
    mode_heating: "Modus: Heizen",
    mode_cooling: "Modus: Kühlen",
    display_only: "Nur anzeigen – schreibt nichts",
    inactive: "Ausgeschaltet",
    externals: "Externe Schalter",
    ext_mode: "Heizen / Kühlen",
    ext_surplus: "EMS: wärmer",
    on: "ein",
    off: "aus",
    heating: "Heizen",
    cooling: "Kühlen",
    unknown: "unbekannt",
    home: "zu Hause",
    not_home: "weg",
    persons: "Personen",
    no_floor: "Weitere Räume",
    actual: "Ist",
    target: "Soll",
    device_target: "Am Gerät",
    humidity_dew: "Feuchte · Taupunkt",
    back: "Alle Räume",
    less: "Weniger",
    choose_area: "Bitte in den Karteneinstellungen einen Bereich auswählen.",
    no_room: "In diesem Bereich ist kein Raum eingerichtet.",
    conf_area: "Bereich",
    conf_compact: "Kompakt, Einzelheiten beim Antippen",
    reason_plan: "Plan {plan}",
    reason_manual: "Plan {plan} · am Gerät manuell {device}",
    reason_off: "Am Gerät ausgeschaltet",
    reason_plan_missing: "Kein Wochenprogramm lesbar",
    reason_no_data: "Gruppe meldet keine Werte",
    tag_plan: "Plan",
    tag_manual: "manuell",
    tag_off: "aus",
    tag_no_data: "keine Daten",
    tag_plan_missing: "kein Plan",
    tag_panels: "+{n} Bedienteile",
    tag_panels_one: "+1 Bedienteil",
    group: "Gruppe",
    control: "Regelfühler",
    panels: "Bedienteile",
    underfloor: "Fußbodenheizung (träge Fläche)",
    radiator: "Heizkörper",
    split: "Split-Gerät",
    automatic_on: "Automatik aktiv",
    automatic_off: "Automatik aus",
    sync_on: "Bedienteil-Abgleich ein",
    sync_off: "Bedienteil-Abgleich aus",
    why: "Warum {t}?",
    why_none: "Warum kein Soll?",
    step_plan: "Plan {p}",
    step_override: "Übersteuerung",
    step_party: "Partymodus",
    step_window: "Fenster",
    step_vacation: "Urlaub",
    step_presence: "Anwesenheit",
    step_guests: "Gäste",
    step_surplus: "EMS: wärmer",
    step_limits: "Grenzen",
    step_result: "Ergebnis",
    step_later: "noch nicht",
    limits_ok: "{min} – {max}",
    limits_min: "mind. {min}",
    limits_max: "max. {max}",
    later_note: "Mit „noch nicht“ markierte Schritte folgen in späteren Stufen.",
    manual_note: "Die Gruppe steht auf manuell, die CCU folgt dem Plan also nicht. Am Gerät sind {t} eingestellt.",
    schedule: "Zeitplan (aus der CCU) · Profil {p}",
    next: "Nächster Wechsel: {d} auf {t}",
    no_next: "Kein Wechsel in der Woche",
    no_schedule: "Dieses Thermostat liefert kein lesbares Wochenprogramm.",
    room_persons: "Anwesenheit – wer zählt für diesen Raum?",
    sensors: "Sensoren",
    temperature: "Temperatur",
    humidity: "Luftfeuchte",
    mean: "Mittelwert",
    min: "Mindestwert",
    max: "Höchstwert",
    worst_dew: "Taupunkt – ungünstigster Fall",
    worst_from: "aus {a} + {b}",
    absolute: "absolute Feuchte {v} g/m³",
    offset: "Offset-Vorschlag",
    offset_text: "{name}: Offset von {a} auf {b}. Der Sollwert bleibt gleich.",
    offset_fine: "{name}: Der Offset {a} passt.",
    offset_limit: "Grenze erreicht – der Fühler sitzt vermutlich ungünstig.",
    offset_wait: "Braucht etwa 30 Minuten Messwerte.",
    offset_hint: "Nur ein Vorschlag, es wird nichts geschrieben.",
    reason_override: "Manuell {value} bis {until}",
    reason_override_absence: "Manuell {value} bis zur Abwesenheit",
    reason_override_open: "Manuell {value} bis auf Widerruf",
    reason_party: "Party {value} bis {until}",
    reason_window: "Fenster offen {value}",
    reason_vacation: "Urlaub {value}",
    reason_presence_work: "Plan {plan} · Arbeit/Schule {value}",
    reason_presence_away: "Plan {plan} · alle weg {value}",
    reason_presence_preheat: "Plan {plan} · Vorheizen {value}",
    reason_presence_far: "Alle weiter weg {value}",
    tag_override: "manuell",
    tag_override_absence: "manuell",
    tag_override_open: "manuell",
    tag_party: "Party",
    tag_window: "Fenster",
    tag_vacation: "Urlaub",
    tag_presence_work: "Arbeit/Schule",
    tag_presence_away: "abwesend",
    tag_presence_preheat: "Vorheizen",
    tag_presence_far: "weiter weg",
    vacation: "Urlaub",
    writing_on: "Schreibt auf die Thermostate",
    writing_off: "Nur Anzeige",
    writes_note: "Wird auf die Thermostate geschrieben.",
    active_profile: "aktiv: {p}",
    profiles_written: "Werden in die CCU geschrieben, sobald sich P1 oder eine Absenkung ändert. Nicht in der CCU bearbeiten, Änderungen werden überschrieben.",
    fold_schedule: "Zeitplan · Profil {p}",
    fold_manual: "Manuell und Party",
    fold_sensors: "Fühler und Taupunkt",
    fold_presence: "Personen und Fenster",
    fold_more: "Profile und Zuordnung",
    inactive_now: "nichts aktiv",
    absence_off: "Abwesenheit wird in diesem Raum nicht berücksichtigt.",
    dew: "Taupunkt",
    valve: "Ventil",
    valve_max: "Ventil (max.)",
    valves: "Ventilöffnung",
    valve_group: "Gruppe",
    valve_falmot: "Fußbodenheizungsaktor",
    valve_trv: "Heizkörperthermostat",
    valve_channel: "Kanal {c}",
    valve_disabled: "Der Ventil-Sensor ist in Homematic IP Local deaktiviert: {names}. Dort aktivieren, um die Öffnung zu sehen.",
    absolute_label: "Absolute Feuchte",
    limits_label: "Grenzen",
    heating: "Heizart",
    raise_info: "Wenn das EMS „wärmer“ meldet",
    reason_surplus: "Plan {plan} · EMS wärmer {value}",
    reason_surplus_stage: "Plan {plan} · EMS wärmer, Stufe {stage}",
    tag_surplus_stage: "EMS wärmer",
    ext_stage: "Stufe {stage}, {reached} von {raised} Räumen am Ziel",
    ext_vacation_calendar: "Urlaubskalender",
    ext_guests_calendar: "Gästekalender",
    reason_cooling_off: "Kühlen aus",
    reason_window_cooling: "Fenster offen, Kühlen aus",
    reason_vacation_cooling: "Urlaub, Kühlen aus",
    reason_presence_far_cooling: "Weiter weg, Kühlen aus",
    tag_cooling_off: "kein Kühlen",
    tag_window_cooling: "Fenster",
    tag_vacation_cooling: "Urlaub",
    tag_presence_far_cooling: "weiter weg",
    cooling_room: "Kühlen",
    shading_open: "Rollo: auf",
    shading_closed: "Rollo: zu",
    shading_shade: "Rollo: schattieren",
    step_humidity: "Feuchte",
    reason_humidity: "Zu feucht, mindestens {value}",
    tag_humidity: "feucht",
    offset_hint_write: "Die Integration schreibt ihn, höchstens alle 6 Stunden.",
    humidity_advice: "Zu feucht: Empfehlung",
    advice_ventilate: "Lüften hilft, die Luft draußen ist trockener.",
    advice_no_airing: "Lüften hilft nicht, die Luft draußen ist nicht trockener.",
    advice_dehumidify: "Entfeuchten hilft.",
    guests_here: "Gäste",
    tag_surplus: "EMS wärmer",
    raise: "Temperaturanhebung",
    raise_hint: "Meldet das EMS „wärmer“, darf der Raum wärmer werden:",
    raise_off: "gar nicht",
    raise_always: "immer",
    raise_day: "nur tagsüber",
    override: "Manuell übersteuern",
    override_hint: "Auch wenn jemand am Thermostat dreht, gilt der Wert bis zur ersten angehakten Bedingung. Ohne Haken gilt er bis auf Widerruf.",
    cond_hours: "für",
    hours_unit: "Stunden",
    cond_switch_point: "bis zum nächsten Schaltpunkt im Plan",
    cond_absence: "bis zur nächsten Abwesenheit",
    party: "Partymodus",
    until: "bis",
    start: "Starten",
    stop: "Beenden",
    calc_only: "Wird vorerst nur berechnet, am Thermostat ändert sich nichts.",
    failed: "Das hat nicht geklappt. Bitte noch einmal versuchen.",
    profiles: "Automatisch erzeugte Profile",
    profile_work: "Arbeit/Schule",
    profile_away: "alle weg",
    profile_line: "Plan {d} · heute {low} bis {high}",
    profiles_note: "Nur berechnet, noch nicht in der CCU gespeichert.",
    windows: "Fenster",
    window_on: "offen",
    window_off: "zu",
  },
};

const STYLE = `
:host { display: block; color: var(--primary-text-color);
  --up: #e67700; --up-bg: rgba(240,140,0,.16); --down: #1c7ed6; --down-bg: rgba(77,171,247,.18);
  --ok: #2b8a3e; --ok-bg: rgba(64,192,87,.16); --bad: #e03131; --bad-bg: rgba(224,49,49,.14);
  --man: #7048e8; --man-bg: rgba(112,72,232,.15);
  --soft: var(--secondary-background-color); --muted: var(--secondary-text-color); }
:host([dark]) { --up: #ffa94d; --down: #74c0fc; --ok: #69db7c; --bad: #ff8787; --man: #b197fc; }
* { box-sizing: border-box; }
.page { display: flex; flex-direction: column; gap: 16px; padding: 4px; }
header.top { display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: flex-end; }
h1 { margin: 0; font-size: 26px; line-height: 1.2; }
h2 { margin: 0; font-size: 13px; font-weight: 600; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
h3 { margin: 8px 0 0; font-size: 16px; }
p { margin: 0; font-size: 13px; line-height: 1.45; color: var(--muted); }
.panel, .room { background: var(--ha-card-background, var(--card-background-color)); border-radius: var(--ha-card-border-radius, 12px); border: 1px solid var(--divider-color); }
.panel { padding: 18px 20px; display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.grid { display: grid; gap: 12px; grid-template-columns: repeat(auto-fill, minmax(min(260px, 100%), 1fr)); }
.two { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(min(320px, 100%), 1fr)); }
.row { display: flex; justify-content: space-between; align-items: center; gap: 12px; font-size: 14px; min-height: 28px; }
.row > :first-child { min-width: 0; overflow-wrap: anywhere; }
.row > :last-child { flex: none; font-weight: 600; }
.pill, .tag { display: inline-block; border-radius: 999px; font-weight: 600; font-size: 12px; padding: 3px 10px; background: var(--soft); }
.pill.big { font-size: 13px; padding: 6px 12px; }
.tag { border-radius: 6px; font-size: 11px; padding: 2px 8px; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; }
.up { color: var(--up); background: var(--up-bg); } .down { color: var(--down); background: var(--down-bg); }
.ok { color: var(--ok); background: var(--ok-bg); } .bad { color: var(--bad); background: var(--bad-bg); }
.man { color: var(--man); background: var(--man-bg); }
button { font: inherit; color: inherit; text-align: left; cursor: pointer; }
button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
.room { display: flex; flex-direction: column; gap: 8px; padding: 12px 16px 14px; border-top: 4px solid var(--divider-color); }
.room.alarm { border-top-color: var(--bad); } .room.manual { border-top-color: var(--man); }
.head { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.head b { font-size: 15px; } .code { font-size: 12px; color: var(--muted); }
.vals { display: flex; align-items: baseline; flex-wrap: wrap; gap: 4px 14px; }
.ist { font-size: 26px; font-weight: 700; } .soll { font-size: 13px; color: var(--muted); } .soll b { color: var(--primary-text-color); }
.why { font-size: 13px; }
.back { align-self: flex-start; background: none; border: 0; padding: 8px 4px; min-height: 44px; color: var(--primary-color); font-weight: 600; }
.figures { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 12px 32px; }
.figures small { display: block; font-size: 13px; color: var(--muted); } .figures > div > b { font-size: 36px; line-height: 1.1; font-weight: 600; white-space: nowrap; }
.figures .target b { color: var(--primary-color); }
.side { display: flex; flex-direction: column; gap: 2px; font-size: 13px; color: var(--muted); } .side b { color: var(--primary-text-color); }
.reason { font-size: 14px; color: var(--primary-text-color); }
.cols { display: grid; gap: 12px; grid-template-columns: repeat(auto-fit, minmax(min(360px, 100%), 1fr)); align-items: start; }
.cols > div { display: flex; flex-direction: column; gap: 12px; min-width: 0; }
details.panel { display: block; padding: 0; }
summary { display: flex; align-items: center; gap: 12px; padding: 0 20px; min-height: 52px; cursor: pointer; list-style: none; border-radius: inherit; }
summary::-webkit-details-marker { display: none; }
summary::after { content: ""; flex: none; width: 8px; height: 8px; border: solid var(--muted); border-width: 0 2px 2px 0; transform: translateY(-2px) rotate(45deg); }
details[open] > summary::after { transform: translateY(2px) rotate(225deg); }
summary:focus-visible { outline: 2px solid var(--primary-color); outline-offset: -2px; }
summary > span { margin-left: auto; font-size: 13px; color: var(--muted); text-align: right; }
.body { display: flex; flex-direction: column; gap: 12px; } details > .body { padding: 4px 20px 18px; }
.row > .text { flex: initial; font-weight: 400; text-align: right; }
.man-text { color: var(--man); } .failed { color: var(--bad); padding: 0 20px; }
.chain { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; } .chain i { font-style: normal; color: var(--muted); }
.link { padding: 6px 12px; border-radius: 10px; background: var(--soft); }
.link.bad { background: var(--bad-bg); }
.link small { display: block; font-size: 11px; font-weight: 600; color: var(--muted); } .link b { font-size: 15px; }
.link.idle b { color: var(--muted); font-weight: 500; text-decoration: line-through; }
.link.result { background: var(--primary-color); color: var(--text-primary-color, #fff); } .link.result small { color: inherit; }
.week { display: grid; grid-template-columns: 36px 1fr; gap: 6px 8px; align-items: center; font-size: 13px; }
.hours { display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); }
.day { display: flex; height: 30px; border-radius: 6px; overflow: hidden; position: relative; }
.day span { display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 600; overflow: hidden; min-width: 0; color: #3d1d00; border-right: 1px solid var(--card-background-color); }
.now { position: absolute; top: 0; bottom: 0; width: 2px; background: var(--primary-text-color); }
.today { color: var(--primary-color); font-weight: 700; }
.check { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; min-height: 40px; font-size: 14px; cursor: pointer; }
.check input[type="checkbox"] { width: 20px; height: 20px; margin: 0; accent-color: var(--primary-color); }
.field { font: inherit; font-size: 15px; color: inherit; background: var(--soft); border: 1px solid var(--divider-color); border-radius: 8px; padding: 8px 10px; min-height: 40px; }
input[type="number"].field { width: 84px; }
.field:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
.line { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; font-size: 14px; }
.act { border: 1px solid var(--primary-color); color: var(--primary-color); background: none; border-radius: 10px; padding: 8px 16px; min-height: 40px; font-weight: 600; }
`;

const escapeHtml = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]
  );

class HmipThermostateCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._room = null;
    this.shadowRoot.addEventListener("click", (event) => {
      const action = event.target.closest("[data-do]");
      if (action) this._act(action);
      const target = event.target.closest("[data-room],[data-back]");
      if (!target) return;
      this._room = target.dataset.room || null;
      this._render();
      this.shadowRoot.querySelector(this._room ? "[data-back]" : "[data-room]")?.focus({ preventScroll: true });
      this._navigated();
    });
    this._draft = {};
    this._folds = {};
    this.shadowRoot.addEventListener(
      "toggle",
      ({ target }) => {
        this._folds[target.dataset.fold] = target.open;
      },
      true
    );
    this.shadowRoot.addEventListener("input", ({ target }) => {
      if (target.dataset.draft) this._draft[target.dataset.draft] = target.value;
    });
    this.shadowRoot.addEventListener("change", ({ target }) => {
      if (target.dataset.cond) this._conditions(target);
      if (target.dataset.raise) {
        target.blur();
        this._send({ action: "set_raise", room_id: target.dataset.raise, mode: target.value });
      }
    });
    // Catch up on the updates that were held back while typing. Not at once,
    // or the button that took the focus would vanish before its click.
    this.shadowRoot.addEventListener("focusout", () => setTimeout(() => this._render(), 250));
  }

  _act(button) {
    const section = button.closest("[data-edit]");
    const room_id = section.dataset.edit;
    const action = button.dataset.do;
    const input = (name) => section.querySelector(`[data-draft="${CSS.escape(`${room_id}:${name}`)}"]`);
    const message = { action, room_id };
    const names = { set_override: ["override"], start_party: ["party", "until"] }[action] ?? [];
    const fields = names.map(input);
    if (fields.some((field) => !field.reportValidity())) return;
    if (fields[0]) message.temperature = Number(fields[0].value);
    if (fields[1]) message.until = fields[1].value;
    button.blur();
    for (const name of names) delete this._draft[`${room_id}:${name}`];
    this._send(message);
  }

  _conditions(input) {
    const section = input.closest("[data-edit]");
    const hours = section.querySelector('[data-cond="hours_value"]');
    if (!hours.reportValidity()) return;
    const checked = (name) => section.querySelector(`[data-cond="${name}"]`).checked;
    const conditions = {
      hours: checked("hours") ? Number(hours.value) : null,
      switch_point: checked("switch_point"),
      absence: checked("absence"),
    };
    delete this._draft[`${section.dataset.edit}:hours`];
    input.blur();
    this._send({ action: "set_conditions", room_id: section.dataset.edit, conditions });
  }

  _send(message) {
    this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/room`, ...message }).then(
      () => this._setFailed(null),
      () => this._setFailed(message.room_id)
    );
  }

  _setFailed(room_id) {
    this._failed = room_id;
    this._render();
  }

  setConfig(config) {
    this._config = config || {};
    this._render();
  }

  _navigated() {
    this.scrollIntoView({ block: "start" });
  }

  static getStubConfig() {
    return {};
  }

  getCardSize() {
    return 12;
  }

  getGridOptions() {
    return { columns: "full" };
  }

  set hass(hass) {
    const before = this._hass;
    this._hass = hass;
    this.toggleAttribute("dark", Boolean(hass.themes?.darkMode));
    if (!before) this._subscribe();
    else if (before.locale?.language !== hass.locale?.language) this._render();
  }

  connectedCallback() {
    this._subscribe();
    this._render();
  }

  disconnectedCallback() {
    this._wanted = false;
    clearTimeout(this._retry);
    this._unsubscribe?.then((stop) => stop()).catch(() => {});
    this._unsubscribe = undefined;
  }

  _subscribe() {
    if (!this._hass || !this.isConnected || this._unsubscribe) return;
    this._wanted = true;
    this._unsubscribe = this._hass.connection.subscribeMessage(
      (data) => {
        this._error = false;
        this._data = data;
        this._render();
      },
      { type: COMMAND }
    );
    this._unsubscribe.catch(() => {
      this._unsubscribe = undefined;
      this._error = true;
      this._render();
      // The integration may still be starting.
      if (this._wanted) this._retry = setTimeout(() => this._subscribe(), 10000);
    });
  }

  /* --- Texts ------------------------------------------------------------ */

  get _language() {
    return this._config?.language || this._hass?.locale?.language || "en";
  }

  _t(key, values = {}) {
    const texts = TEXTS[this._language] || TEXTS[this._language.split("-")[0]] || {};
    const text = texts[key] ?? TEXTS.en[key] ?? key;
    return text.replace(/\{(\w+)\}/g, (_, name) => values[name] ?? "");
  }

  _num(value, unit = "", digits = 1) {
    if (value === null || value === undefined) return "–";
    const text = new Intl.NumberFormat(this._language, {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
    }).format(value);
    return text + (unit ? ` ${unit}` : "");
  }

  _deg(value) {
    return this._num(value, "°C");
  }

  _reason(room) {
    return this._t(`reason_${room.reason}`, {
      plan: this._num(room.plan),
      device: this._num(room.device_target),
      value: this._num(room.reason_params.value, room.reason_params.relative ? "K" : ""),
      until: room.reason_params.until?.slice(11, 16),
      stage: room.reason_params.stage,
    });
  }

  _stateText(value) {
    return TEXTS.en[value] ? this._t(value) : value;
  }

  /* --- Rendering -------------------------------------------------------- */

  _render() {
    if (!this._hass) return;
    // Never take away a field somebody is typing in.
    if (this.shadowRoot.activeElement?.matches("input, select")) return;
    let body;
    if (!this._data) {
      body = `<div class="panel"><p>${this._t(this._error ? "error" : "loading")}</p></div>`;
    } else {
      body = this._body();
    }
    const html = `<style>${STYLE}</style><div class="page">${body}</div>`;
    if (html === this._html) return;
    // Keep the keyboard focus over an update.
    const focused = this.shadowRoot.activeElement;
    const selector = focused?.dataset.room
      ? `[data-room="${CSS.escape(focused.dataset.room)}"]`
      : focused && "back" in focused.dataset
        ? "[data-back]"
        : focused?.matches("summary")
          ? `[data-fold="${focused.parentElement.dataset.fold}"] > summary`
          : null;
    this._html = html;
    this.shadowRoot.innerHTML = html;
    if (selector) this.shadowRoot.querySelector(selector)?.focus({ preventScroll: true });
  }

  _body() {
    const room = this._room && this._data.rooms[this._room];
    return room ? this._detail(room, this._t("back")) : this._overview();
  }

  _personPill(person) {
    const css = { home: "ok", null: "" }[person.state] ?? "down";
    const text = person.state ? this._stateText(person.state) : this._t("unknown");
    return `<div class="row"><span>${escapeHtml(person.name)}</span>
      <span class="pill ${css}">${escapeHtml(text)}</span></div>`;
  }

  _overview() {
    const data = this._data;
    const rooms = Object.values(data.rooms);
    const cooling = data.mode === "cooling";
    const status = [
      `<span class="pill big ${cooling ? "down" : "up"}">${this._t(`mode_${data.mode}`)}</span>`,
    ];
    if (data.vacation) status.push(`<span class="pill big down">${this._t("vacation")}</span>`);
    if (!data.active) status.push(`<span class="pill big bad">${this._t("inactive")}</span>`);
    else if (data.display_only)
      status.push(`<span class="pill big down">${this._t("display_only")}</span>`);

    const blocks = [];
    if (data.externals.length || Object.keys(data.calendars || {}).length) {
      const list = data.externals.map((item) => {
        // person.* as a switch reports home and not_home
        const value = { home: "on", not_home: "off" }[item.state] ?? item.state;
        const text = value === null ? this._t("unknown") : this._stateText(value);
        let extra = "";
        if (item.key === "surplus" && data.surplus?.raised)
          extra = ` · ${this._t("ext_stage", data.surplus)}`;
        return `<div class="row"><span>${this._t(`ext_${item.key}`)}</span><span>${escapeHtml(text + extra)}</span></div>`;
      });
      for (const [key, state] of Object.entries(data.calendars || {}))
        list.push(
          `<div class="row"><span>${this._t(`ext_${key}_calendar`)}</span><span>${escapeHtml(state === null ? this._t("unknown") : this._stateText(state))}</span></div>`
        );
      blocks.push(`<section class="panel"><h2>${this._t("externals")}</h2>${list.join("")}</section>`);
    }
    if (data.persons.length)
      blocks.push(
        `<section class="panel"><h2>${this._t("persons")}</h2>${data.persons
          .map((p) => this._personPill(p))
          .join("")}</section>`
      );

    const floors = new Map();
    for (const room of rooms) {
      const name = room.floor?.name ?? "";
      if (!floors.has(name)) floors.set(name, { level: room.floor?.level ?? -Infinity, rooms: [] });
      floors.get(name).rooms.push(room);
    }
    const sections = [...floors.entries()]
      .sort((a, b) => b[1].level - a[1].level)
      .map(([name, floor]) => {
        const tiles = floor.rooms
          .sort((a, b) => (a.code || a.name).localeCompare(b.code || b.name, this._language, { numeric: true }))
          .map((r) => this._tile(r));
        return `<section><h3>${escapeHtml(name || this._t("no_floor"))}</h3>
          <div class="grid" style="margin-top:10px">${tiles.join("")}</div></section>`;
      });

    const title = this._config?.title ?? this._t("title");
    return `<header class="top"><div><h1>${escapeHtml(title)}</h1>
      <p>${this._t("rooms", { n: rooms.length })}</p></div>
      <div class="tags">${status.join("")}</div></header>
      ${blocks.length ? `<div class="two">${blocks.join("")}</div>` : ""}
      ${sections.join("")}`;
  }

  _tile(room) {
    const kind = room.reason.split("_")[0];
    const manual = ["manual", "override", "party"].includes(kind);
    const css = room.reason === "no_data" ? "alarm" : manual ? "manual" : "";
    const tagCss = manual
      ? "man"
      : { no_data: "bad", plan_missing: "bad", window: "bad", vacation: "down" }[room.reason] ??
        (kind === "presence" ? "down" : "");
    const tags = [`<span class="tag ${tagCss}">${this._t(`tag_${room.reason}`)}</span>`];
    if (room.panels.length === 1) tags.push(`<span class="tag">${this._t("tag_panels_one")}</span>`);
    else if (room.panels.length)
      tags.push(`<span class="tag">${this._t("tag_panels", { n: room.panels.length })}</span>`);
    return `<button class="room ${css}" data-room="${escapeHtml(room.id)}">
      <span class="head"><b>${escapeHtml(room.name)}</b><span class="code">${escapeHtml(room.code)}</span></span>
      <span class="vals"><span class="ist">${this._deg(room.temperature.result)}</span>
        <span class="soll">${this._t("target")} <b>${this._deg(room.target)}</b> · ${this._num(room.humidity.result, "%", 0)}${
          this._hasValve(room) ? ` · ${this._t("valve")} ${this._num(room.valves.max, "%", 0)}` : ""
        }</span></span>
      <span class="why">${this._reason(room)}</span>
      <span class="tags">${tags.join("")}</span></button>`;
  }

  _detail(room, back) {
    const status = [
      `<span class="pill ${room.automatic ? "ok" : ""}">${this._t(room.automatic ? "automatic_on" : "automatic_off")}</span>`,
    ];
    if (room.cooling) status.push(`<span class="pill">${this._t("cooling_room")}</span>`);
    if (room.shading) status.push(`<span class="pill">${this._t(`shading_${room.shading.state}`)}</span>`);
    status.push(`<span class="pill ${room.writing ? "up" : ""}">${this._t(room.writing ? "writing_on" : "writing_off")}</span>`);
    if (room.active_profile && room.active_profile !== "P1")
      status.push(`<span class="pill down">${this._t("active_profile", { p: room.active_profile })}</span>`);
    if (room.panels.length)
      status.push(
        `<span class="pill ${room.panel_sync ? "ok" : ""}">${this._t(room.panel_sync ? "sync_on" : "sync_off")}</span>`
      );
    const big = [
      [this._t("actual"), this._deg(room.temperature.result), ""],
      [this._t("target"), this._deg(room.target), "target"],
    ];
    if (room.reason === "manual") big.push([this._t("device_target"), this._deg(room.device_target), ""]);
    const small = [
      [this._t("humidity"), this._num(room.humidity.result, "%", 0)],
      [this._t("dew"), this._deg(room.dew_point?.value)],
    ];
    if (this._hasValve(room))
      small.push([this._t(room.valves.single ? "valve" : "valve_max"), this._num(room.valves.max, "%", 0)]);
    return `${back ? `<button class="back" data-back>← ${back}</button>` : ""}
      <header class="panel">
        <div class="head"><h1>${escapeHtml(room.name)}</h1><span class="code">${escapeHtml(room.code)}</span></div>
        <div class="figures">
          ${big.map(([k, v, css]) => `<div class="${css}"><small>${k}</small><b>${v}</b></div>`).join("")}
          <div class="side">${small.map(([k, v]) => `<span>${k} <b>${v}</b></span>`).join("")}</div>
        </div>
        ${this._chain(room)}
        <div class="tags">${status.join("")}</div></header>
      <div class="cols"><div>${this._week(room)}</div>
      <div>${this._edit(room)}${this._raise(room)}${this._presence(room)}${this._sensors(room)}${this._more(room)}</div></div>`;
  }

  /* A section that can be folded. What the user opened stays open. */
  _fold(key, title, summary, body, open = false) {
    return `<details class="panel" data-fold="${key}" ${this._folds[key] ?? open ? "open" : ""}>
      <summary><h2>${title}</h2><span>${summary}</span></summary><div class="body">${body}</div></details>`;
  }

  _chain(room) {
    const item = (label, value, css = "") => `<div class="link ${css}"><small>${label}</small><b>${value}</b></div>`;
    const links = [];
    for (const step of room.steps) {
      const label = this._t(`step_${step.key}`, { p: room.profile ?? "" });
      // Only what has a say
      if (step.state === "inactive") continue;
      if (step.key === "plan") links.push(item(label, this._deg(step.result)));
      else if (step.key === "limits")
        links.push(
          item(label, this._t(step.reason, { min: this._num(step.params.min), max: this._num(step.params.max) }), "bad")
        );
      else
        links.push(
          item(
            label,
            step.params.relative
              ? `${step.params.value > 0 ? "+" : ""}${this._num(step.params.value, "K")}`
              : this._deg(step.params.value),
            step.state === "active" ? "" : "idle"
          )
        );
    }
    let note = this._reason(room);
    if (room.reason === "manual") note = this._t("manual_note", { t: this._deg(room.device_target) });
    if (links.length < 2) return `<p class="reason">${note}</p>`;
    links.push(item(this._t("step_result"), this._deg(room.target), "result"));
    return `<p class="reason">${note}</p><div class="chain">${links.join("<i>›</i>")}</div>`;
  }

  _presence(room) {
    if (!room.persons.length && !room.windows.length) return "";
    const windows = room.windows.map(
      (w) =>
        `<div class="row"><span>${escapeHtml(w.name)}</span><span>${this._t(w.state ? `window_${w.state}` : "unknown")}</span></div>`
    );
    const home = room.persons.filter((p) => p.state === "home").length;
    let summary = room.persons.length ? `${home}/${room.persons.length} ${this._t("home")}` : "";
    if (room.guests) summary = summary ? `${summary} · ${this._t("guests_here")}` : this._t("guests_here");
    return this._fold(
      "presence",
      this._t("fold_presence"),
      summary,
      `${room.guests ? `<span class="pill up">${this._t("guests_here")}</span>` : ""}${room.persons.map((p) => this._personPill(p)).join("")}${windows.join("")}
       ${room.absence ? "" : `<p>${this._t("absence_off")}</p>`}`
    );
  }

  _more(room) {
    const rows = [
      [this._t("group"), room.climate_name],
      [this._t("panels"), room.panels.map((p) => p.name).join(", ")],
      [this._t("heating"), room.heating_type ? this._t(room.heating_type) : ""],
      [this._t("limits_label"), `${this._num(room.limits.min)} – ${this._deg(room.limits.max)}`],
    ].filter((row) => row[1]);
    return this._fold(
      "more",
      this._t("fold_more"),
      "",
      `${this._profiles(room)}${rows
        .map(([k, v]) => `<div class="row"><span>${k}</span><span class="text">${escapeHtml(v)}</span></div>`)
        .join("")}`
    );
  }

  _edit(room) {
    const value = (name, fallback) => escapeHtml(this._draft[`${room.id}:${name}`] ?? fallback);
    const field = (name, type, fallback, more = "", label = name) =>
      `<input class="field" type="${type}" required data-draft="${escapeHtml(room.id)}:${name}"
        aria-label="${this._t(label)}" value="${value(name, fallback)}" ${more}>`;
    const range = `min="${Math.max(room.limits.min ?? 5, 5)}" max="${Math.min(room.limits.max ?? 30, 30)}" step="0.5"`;
    const button = (action, text) => `<button class="act" data-do="${action}">${this._t(text)}</button>`;
    const { hours, switch_point, absence } = room.conditions;
    const check = (name, on, more = "") =>
      `<label class="check"><input type="checkbox" data-cond="${name}" ${on ? "checked" : ""}>${this._t(`cond_${name}`)}${more}</label>`;
    const until = (item) => item.until?.slice(11, 16);
    const preset = room.target ?? 21;
    let override;
    if (room.override) {
      const key = room.override.until ? "" : room.override.absence ? "_absence" : "_open";
      override = `<b>${this._t(`reason_override${key}`, { value: this._deg(room.override.value), until: until(room.override) })}</b>
        ${button("clear_override", "stop")}`;
    } else override = `${field("override", "number", preset, range)} °C ${button("set_override", "start")}`;
    const party = room.party
      ? `<b>${this._t("reason_party", { value: this._deg(room.party.value), until: until(room.party) })}</b> ${button("stop_party", "stop")}`
      : `<b>${this._t("party")}</b> ${field("party", "number", preset, range)} °C ${this._t("until")}
         ${field("until", "time", "23:00")} ${button("start_party", "start")}`;
    const active = room.party ?? room.override;
    const summary = active ? `<b class="man-text">${this._reason(room)}</b>` : this._t("inactive_now");
    const hoursField = `<input class="field" type="number" required data-cond="hours_value" data-draft="${escapeHtml(room.id)}:hours"
      aria-label="${this._t("hours_unit")}" min="0.5" max="72" step="0.5" value="${value("hours", hours ?? 3)}">`;
    return this._fold(
      "manual",
      this._t("fold_manual"),
      summary,
      `<div data-edit="${escapeHtml(room.id)}" class="body">
        <div class="line"><b>${room.override ? "" : this._t("override")}</b> ${override}</div>
        <div class="line">${party}</div>
        <p>${this._t("override_hint")}</p>
        <div><div class="line">${check("hours", hours !== null)} ${hoursField} ${this._t("hours_unit")}</div>
        ${check("switch_point", switch_point)}${check("absence", absence)}</div>
        <p>${this._t(room.writing ? "writes_note" : "calc_only")}</p>
      </div>`,
      Boolean(active)
    ) + (this._failed === room.id ? `<p class="failed" role="alert">${this._t("failed")}</p>` : "");
  }

  _raise(room) {
    const options = ["off", "always", "day"].map(
      (mode) => `<option value="${mode}" ${mode === room.raise_mode ? "selected" : ""}>${this._t(`raise_${mode}`)}</option>`
    );
    return `<section class="panel"><label class="row"><span><h2>${this._t("raise")}</h2><p>${this._t("raise_info")}</p></span>
      <select class="field" data-raise="${escapeHtml(room.id)}">${options.join("")}</select></label></section>`;
  }

  _profiles(room) {
    if (!room.profiles.length) return "";
    const day = (new Date(`${this._data.time.slice(0, 10)}T12:00:00Z`).getUTCDay() + 6) % 7;
    const rows = room.profiles.map((item) => {
      const temperatures = item.week[day].map((block) => block[2]);
      const text = this._t("profile_line", {
        d: this._num(item.delta, "K"),
        low: this._num(Math.min(...temperatures)),
        high: this._deg(Math.max(...temperatures)),
      });
      return `<div class="row"><span>${item.profile} · ${this._t(`profile_${item.kind}`)}</span><span style="font-weight:400">${text}</span></div>`;
    });
    return `<b>${this._t("profiles")}</b>${rows.join("")}<p>${this._t(room.writing ? "profiles_written" : "profiles_note")}</p>`;
  }

  _week(room) {
    const all = room.week.flat().map((b) => b[2]);
    const title = this._t("fold_schedule", { p: room.profile ?? "–" });
    if (!all.length) return this._fold("schedule", title, "", `<p>${this._t("no_schedule")}</p>`, true);
    const low = Math.min(...all);
    const span = Math.max(...all) - low || 1;
    // The time of Home Assistant, not of the browser
    const [, hh, mm] = /T(\d\d):(\d\d)/.exec(this._data.time);
    const today = (new Date(`${this._data.time.slice(0, 10)}T12:00:00Z`).getUTCDay() + 6) % 7;
    const dayName = new Intl.DateTimeFormat(this._language, { weekday: "short", timeZone: "UTC" });
    const rows = room.week.map((blocks, day) => {
      const cells = blocks.map(([start, end, t]) => {
        const alpha = (0.25 + (0.75 * (t - low)) / span).toFixed(2);
        const label = end - start >= 60 ? `${this._num(t)}°` : "";
        return `<span style="flex:${end - start} 1 0;background:color-mix(in srgb, #f08c00 ${Math.round(alpha * 100)}%, #fff3e0)" title="${this._deg(t)}">${label}</span>`;
      });
      const marker =
        day === today ? `<i class="now" style="left:${((+hh * 60 + +mm) / 14.4).toFixed(2)}%"></i>` : "";
      // 2024-01-01 was a Monday
      const name = dayName.format(new Date(Date.UTC(2024, 0, 1 + day)));
      return `<span class="${day === today ? "today" : ""}">${name}</span><div class="day">${cells.join("")}${marker}</div>`;
    });
    let next = this._t("no_next");
    if (room.next_switch) {
      // Wall clock time of Home Assistant
      const at = new Date(`${room.next_switch.at.slice(0, 16)}:00Z`);
      const d = new Intl.DateTimeFormat(this._language, {
        weekday: "short", hour: "2-digit", minute: "2-digit", timeZone: "UTC",
      }).format(at);
      next = this._t("next", { d, t: this._deg(room.next_switch.temperature) });
    }
    return this._fold("schedule", title, "", `<p>${next}</p>
      <div class="week"><span></span><div class="hours">${[0, 6, 12, 18, 24].map((h) => `<span>${h}</span>`).join("")}</div>${rows.join("")}</div>`, true);
  }

  _hasValve(room) {
    return !!room.valves?.items?.length;
  }

  /* Valve opening: with one valve device only its largest value (in the
     header), with several every source and the largest value. */
  _valves(room) {
    const v = room.valves;
    if (!v) return "";
    if (!v.items.length) {
      if (!v.disabled.length) return "";
      return `<div><b>${this._t("valves")}</b><p>${escapeHtml(this._t("valve_disabled", { names: v.disabled.join(", ") }))}</p></div>`;
    }
    if (v.single) {
      // Several channels of one actuator are still worth a look.
      const only = v.items.find((i) => i.kind !== "group") ?? v.items[0];
      if (only.channels.length < 2) return "";
    }
    const pct = (value) => this._num(value, "%", 0);
    const rows = v.items
      .map((i) => {
        const head = `<div class="row"><span>${escapeHtml(i.name)} <small>· ${this._t(`valve_${i.kind}`)}</small></span><span>${pct(i.value)}</span></div>`;
        const channels =
          i.channels.length > 1
            ? i.channels
                .map(
                  (c) =>
                    `<div class="row" style="padding-left:12px"><span>${this._t("valve_channel", { c: escapeHtml(c.channel) })}</span><span style="font-weight:400">${pct(c.value)}</span></div>`
                )
                .join("")
            : "";
        return head + channels;
      })
      .join("");
    return `<div><div class="row"><b>${this._t("valves")}</b><span>${this._t("max")} ${pct(v.max)}</span></div>${rows}</div>`;
  }

  _sensors(room) {
    // The thermostat of the group only repeats the values of the group.
    const own = [room.climate, room.control_entity];
    const list = (key, unit, digits) => {
      const group = room[key];
      const items = group.items.length > 1 ? group.items : group.items.filter((i) => !own.includes(i.entity_id));
      if (!items.length) return "";
      const head =
        items.length > 1
          ? `<span>${this._t(group.aggregation)} ${this._num(group.result, unit, digits)}</span>`
          : "";
      return `<div><div class="row"><b>${this._t(key)}</b>${head}</div>
        ${items
          .map((i) => `<div class="row"><span>${escapeHtml(i.name)}</span><span>${this._num(i.value, unit, digits)}</span></div>`)
          .join("")}</div>`;
    };
    const dew = room.dew_point;
    const groupOnly = [...room.temperature.items, ...room.humidity.items].every((i) => own.includes(i.entity_id));
    const dewHtml = dew
      ? `<div class="row"><span>${this._t("dew")}</span><span>${this._deg(dew.value)}</span></div>
         ${groupOnly ? "" : `<p>${escapeHtml(this._t("worst_from", { a: dew.temperature_source, b: dew.humidity_source }))}</p>`}
         <div class="row"><span>${this._t("absolute_label")}</span><span>${this._num(dew.absolute_humidity, "g/m³")}</span></div>`
      : "";
    let offset = "";
    if (room.control_thermostat) {
      const o = room.offset;
      let lines;
      if (!o) lines = [this._t("offset_wait")];
      else {
        const values = { name: o.thermostat, a: this._num(o.current, "K"), b: this._num(o.suggested, "K") };
        lines = [this._t(o.current === o.suggested ? "offset_fine" : "offset_text", values)];
        if (o.limit_reached) lines.push(this._t("offset_limit"));
      }
      lines.push(this._t(room.offset_switch ? "offset_hint_write" : "offset_hint"));
      offset = `<div><b>${this._t("offset")}</b>${lines.map((l) => `<p>${escapeHtml(l)}</p>`).join("")}</div>`;
    }
    const ha = room.humidity_advice;
    if (ha && ha.damp) {
      const lines = [ha.ventilate ? this._t("advice_ventilate") : this._t("advice_no_airing"), this._t("advice_dehumidify")];
      offset += `<div><b>${this._t("humidity_advice")}</b>${lines.map((l) => `<p>${escapeHtml(l)}</p>`).join("")}</div>`;
    }
    return this._fold(
      "sensors",
      this._t("fold_sensors"),
      groupOnly ? "" : `${this._deg(room.temperature.result)} · ${this._num(room.humidity.result, "%", 0)}`,
      `${list("temperature", "°C", 1)}${list("humidity", "%", 0)}${this._valves(room)}<div>${dewHtml}</div>${offset}`
    );
  }
}

/* Everything about the room of one area, for the dashboard of that room. */
class HmipThermostateRoomCard extends HmipThermostateCard {
  static getStubConfig(hass) {
    const devices = Object.values(hass?.entities ?? {})
      .filter((entity) => entity.platform === DOMAIN)
      .map((entity) => hass.devices?.[entity.device_id]);
    const area = devices.find((device) => device?.area_id)?.area_id;
    return area ? { area } : {};
  }

  static getConfigForm() {
    const texts = TEXTS[document.documentElement.lang.split("-")[0]] ?? TEXTS.en;
    return {
      schema: [
        { name: "area", required: true, selector: { area: { entity: { domain: "climate" } } } },
        { name: "compact", selector: { boolean: {} } },
      ],
      computeLabel: (field) => texts[`conf_${field.name}`],
    };
  }

  getCardSize() {
    return this._config?.compact ? 3 : 12;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _navigated() {
    this.scrollIntoView({ block: "nearest" });
  }

  _body() {
    // "room" takes the name or the code, for areas with several rooms
    const { area, room: wanted, compact } = this._config;
    if (!area && !wanted) return `<div class="panel"><p>${this._t("choose_area")}</p></div>`;
    const rooms = Object.values(this._data.rooms).filter((room) =>
      wanted ? [room.id, room.name, room.code].includes(wanted) : room.areas.includes(area)
    );
    if (!rooms.length) return `<div class="panel"><p>${this._t("no_room")}</p></div>`;
    return rooms
      .map((room) => {
        if (!compact) return this._detail(room);
        return room.id === this._room ? this._detail(room, this._t("less")) : this._tile(room);
      })
      .join("");
  }
}

if (!customElements.get(ROOM_TYPE)) {
  customElements.define(ROOM_TYPE, HmipThermostateRoomCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: ROOM_TYPE,
    name: "HA HMIP Thermostate: Raum / Room",
    description: "Everything about one room / Alles zu einem Raum",
    documentationURL: "https://github.com/themicro1/HA-HMIP-Thermostate",
  });
}

if (!customElements.get(TYPE)) {
  customElements.define(TYPE, HmipThermostateCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: TYPE,
    name: "HA HMIP Thermostate",
    description: "Overview and details of all rooms / Übersicht und Details aller Räume",
    documentationURL: "https://github.com/themicro1/HA-HMIP-Thermostate",
  });
}
