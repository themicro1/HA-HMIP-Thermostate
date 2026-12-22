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
    conf_compact: "Compact with gear, more under “Details”",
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
    heating_underfloor: "Underfloor heating (slow)",
    heating_radiator: "Radiator",
    heating_ceiling: "Ceiling heating",
    heating_wall: "Wall heating",
    heating_infrared: "Infrared heating",
    heating_fan_coil: "Fan coil unit",
    heating_split: "Split unit",
    heating_air: "Air heating",
    heating_stove: "Stove",
    heating_other: "Other",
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
    reason_presence_away_persons: "Schedule {plan} · {persons} away {value}",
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
    valve_disabled: "Valve sensors disabled in Homematic IP Local: {names}. Enable them there to see their opening.",
    absolute_label: "Absolute humidity",
    limits_label: "Limits",
    heating: "Heating",
    raise_info: "When the energy management reports “warmer”",
    reason_surplus: "Schedule {plan} · EMS warmer {value}",
    reason_surplus_stage: "Schedule {plan} · EMS warmer, step {stage}",
    reason_add_surplus: "EMS {value}",
    reason_add_surplus_stage: "EMS step {stage}",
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
    act_idle: "idle",
    act_heat1: "heating",
    act_heat2: "heating hard",
    act_cool1: "cooling",
    act_cool2: "cooling hard",
    settings: "Settings",
    details: "Details",
    history: "History",
    history_open: "open history",
    history_close: "Close",
    history_empty: "Nothing recorded yet in this period.",
    history_failed: "The history could not be loaded. It needs the Home Assistant integrations Recorder and History.",
    history_now: "Now",
    history_24: "24 hours",
    history_72: "3 days",
    history_168: "7 days",
    automatic: "Automatic",
    lower: "Lower target",
    higher: "Raise target",
    sw_write: "Write to the thermostats",
    sw_write_hint: "otherwise display only",
    sw_absence: "Consider absence",
    sw_absence_hint: "work/school, everybody away",
    sw_humidity: "Humidity protection",
    sw_humidity_hint: "minimum temperature when too damp",
    sw_cooling: "Cooling",
    sw_cooling_hint: "the room may cool (P4)",
    sw_panel_sync: "Panel sync",
    sw_panel_sync_hint: "panels outside the group",
    sw_offset_write: "Write offset",
    sw_offset_write_hint: "of the control thermostat",
    room_settings: "Sensors, windows and limits: Settings › Devices › HA HMIP Thermostate › Change room",
    tab_p1: "P1 heating",
    tab_p4: "P4 cooling",
    edit_hint: "Tap a day to edit it.",
    edit_day: "Edit {d} · {p}",
    split: "Split a period",
    remove: "Remove period",
    warmer: "warmer",
    colder: "colder",
    until_time: "until",
    copy_to: "Also use for these days",
    discard: "Discard",
    save: "Save to the CCU",
    saving: "Saving …",
    writes_group: "Writes to the group.",
    writes_panels: "Writes to the group and {n} panels.",
    writes_panel_one: "Writes to the group and its panel.",
    too_many: "At most 13 periods per day.",
    no_p4: "P4 is empty or not readable yet.",
    fill_open: "P1 → P4 with difference …",
    fill_title: "Fill P4 from P1",
    fill_hint: "Fills the cooling program P4 from P1, shifted by the difference. Replaces the previous P4.",
    fill_preview: "Preview {d}",
    fill_go: "Replace P4",
    difference: "Difference",
    cancel: "Cancel",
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
    conf_compact: "Kompakt mit Zahnrad, Einzelheiten unter „Details“",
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
    heating_underfloor: "Fußbodenheizung (träge Fläche)",
    heating_radiator: "Heizkörper",
    heating_ceiling: "Deckenheizung",
    heating_wall: "Wandheizung",
    heating_infrared: "Infrarotheizung",
    heating_fan_coil: "Gebläsekonvektor",
    heating_split: "Split-Gerät",
    heating_air: "Luftheizung",
    heating_stove: "Ofen",
    heating_other: "Sonstige",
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
    reason_presence_away_persons: "Plan {plan} · {persons} weg {value}",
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
    valve_disabled: "In Homematic IP Local deaktivierte Ventil-Sensoren: {names}. Dort aktivieren, um ihre Öffnung zu sehen.",
    absolute_label: "Absolute Feuchte",
    limits_label: "Grenzen",
    heating: "Heizart",
    raise_info: "Wenn das EMS „wärmer“ meldet",
    reason_surplus: "Plan {plan} · EMS wärmer {value}",
    reason_surplus_stage: "Plan {plan} · EMS wärmer, Stufe {stage}",
    reason_add_surplus: "EMS {value}",
    reason_add_surplus_stage: "EMS Stufe {stage}",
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
    act_idle: "tut nichts",
    act_heat1: "heizt",
    act_heat2: "heizt stark",
    act_cool1: "kühlt",
    act_cool2: "kühlt stark",
    settings: "Einstellungen",
    details: "Details",
    history: "Verlauf",
    history_open: "Verlauf öffnen",
    history_close: "Schließen",
    history_empty: "Für diesen Zeitraum ist noch nichts aufgezeichnet.",
    history_failed: "Der Verlauf konnte nicht geladen werden. Er braucht die Home-Assistant-Integrationen Recorder und Verlauf.",
    history_now: "Jetzt",
    history_24: "24 Stunden",
    history_72: "3 Tage",
    history_168: "7 Tage",
    automatic: "Automatik",
    lower: "Soll senken",
    higher: "Soll erhöhen",
    sw_write: "Auf Thermostate schreiben",
    sw_write_hint: "sonst nur anzeigen",
    sw_absence: "Abwesenheit berücksichtigen",
    sw_absence_hint: "Arbeit/Schule, alle weg",
    sw_humidity: "Feuchteschutz",
    sw_humidity_hint: "Mindesttemperatur, wenn zu feucht",
    sw_cooling: "Kühlen",
    sw_cooling_hint: "Raum darf kühlen (P4)",
    sw_panel_sync: "Bedienteil-Abgleich",
    sw_panel_sync_hint: "Bedienteile außerhalb der Gruppe",
    sw_offset_write: "Offset schreiben",
    sw_offset_write_hint: "des Regel-Thermostats",
    room_settings: "Fühler, Fenster und Grenzen: Einstellungen › Geräte › HA HMIP Thermostate › Raum ändern",
    tab_p1: "P1 Heizen",
    tab_p4: "P4 Kühlen",
    edit_hint: "Tag antippen zum Bearbeiten.",
    edit_day: "{d} bearbeiten · {p}",
    split: "Zeitraum teilen",
    remove: "Zeitraum löschen",
    warmer: "wärmer",
    colder: "kälter",
    until_time: "bis",
    copy_to: "Auch für diese Tage übernehmen",
    discard: "Verwerfen",
    save: "In CCU speichern",
    saving: "Speichert …",
    writes_group: "Schreibt in die Gruppe.",
    writes_panels: "Schreibt in die Gruppe und {n} Bedienteile.",
    writes_panel_one: "Schreibt in die Gruppe und ihr Bedienteil.",
    too_many: "Höchstens 13 Zeiträume je Tag.",
    no_p4: "P4 ist noch leer oder nicht lesbar.",
    fill_open: "P1 → P4 mit Differenz …",
    fill_title: "P4 aus P1 füllen",
    fill_hint: "Füllt das Kühlprogramm P4 aus P1, um die Differenz verschoben. Überschreibt das bisherige P4.",
    fill_preview: "Vorschau {d}",
    fill_go: "P4 überschreiben",
    difference: "Differenz",
    cancel: "Abbrechen",
  },
};

const STYLE = `
:host { display: block; color: var(--primary-text-color);
  --up: #e67700; --up-bg: rgba(240,140,0,.16); --down: #1c7ed6; --down-bg: rgba(77,171,247,.18);
  --ok: #2b8a3e; --ok-bg: rgba(64,192,87,.16); --bad: #e03131; --bad-bg: rgba(224,49,49,.14);
  --man: #7048e8; --man-bg: rgba(112,72,232,.15); --win: #0c8599; --win-bg: rgba(21,170,191,.15);
  --heat: #f08c00; --cool: #1c7ed6;
  --soft: var(--secondary-background-color); --muted: var(--secondary-text-color); }
:host([dark]) { --up: #ffa94d; --down: #74c0fc; --ok: #69db7c; --bad: #ff8787; --man: #b197fc; --win: #66d9e8;
  --heat: #ff922b; --cool: #4dabf7; }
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
.room { display: flex; flex-direction: column; gap: 8px; padding: 12px 16px 14px; overflow: hidden; }
/* Edge: why the target differs from the plan. Background: what the valves do. */
.marked { border-width: 2px; }
.edge-down { border-color: var(--down); } .edge-up { border-color: var(--up); } .edge-man { border-color: var(--man); }
.edge-win { border-color: var(--win); } .edge-bad { border-color: var(--bad); border-style: dashed; }
.heat1 { --tint: rgba(255,140,0,.08); } .heat2 { --tint: rgba(255,140,0,.18); }
.cool1 { --tint: rgba(64,150,255,.09); } .cool2 { --tint: rgba(64,150,255,.19); }
.heat1, .heat2, .cool1, .cool2 { background: linear-gradient(var(--tint), var(--tint)), var(--ha-card-background, var(--card-background-color)); }
.doing { font-size: 12px; color: var(--muted); } .doing b { font-weight: 600; }
.heat1 .doing b, .heat2 .doing b { color: var(--heat); } .cool1 .doing b, .cool2 .doing b { color: var(--cool); }
.vbar { display: block; height: 4px; margin: 2px -16px -14px; background: var(--soft); }
.vbar i { display: block; height: 100%; background: var(--muted); }
.heat1 .vbar i, .heat2 .vbar i { background: var(--heat); } .cool1 .vbar i, .cool2 .vbar i { background: var(--cool); }
.tag.win { color: var(--win); background: var(--win-bg); }
/* Compact card */
.face { gap: 12px; }
.face .head { align-items: center; } .face .head > b { flex: 1; min-width: 0; }
.icon { flex: none; width: 44px; height: 44px; margin: -10px -12px -10px 0; border: 0; background: none; color: var(--muted); display: flex; align-items: center; justify-content: center; border-radius: 50%; }
.dial { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.dial small { display: block; font-size: 12px; color: var(--muted); }
.dial .ist { font-size: 34px; font-weight: 600; line-height: 1.1; white-space: nowrap; }
.set { display: flex; align-items: center; gap: 8px; }
.set > div { text-align: center; min-width: 72px; } .set b { font-size: 24px; color: var(--primary-color); white-space: nowrap; }
.round { width: 44px; height: 44px; border-radius: 50%; border: 1px solid var(--divider-color); background: var(--soft); font-size: 22px; line-height: 1; text-align: center; padding: 0; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; } .chips span { font-size: 12px; padding: 4px 10px; border-radius: 999px; background: var(--soft); }
.quick { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; }
.quick button { min-height: 44px; border-radius: 10px; border: 0; background: var(--soft); font-weight: 600; font-size: 13px; text-align: center; }
.quick button[aria-pressed="true"] { background: color-mix(in srgb, var(--primary-color) 18%, transparent); color: var(--primary-color); }
.sw { display: flex; align-items: center; gap: 12px; min-height: 48px; width: 100%; border: 0; background: none; padding: 0; }
.sw > span:first-child { flex: 1; display: flex; flex-direction: column; } .sw small { font-size: 12px; color: var(--muted); }
.track { flex: none; width: 40px; height: 22px; border-radius: 999px; background: var(--divider-color); position: relative; }
.track::after { content: ""; position: absolute; top: 2px; left: 2px; width: 18px; height: 18px; border-radius: 50%; background: var(--muted); transition: left .15s; }
.sw[aria-checked="true"] .track { background: color-mix(in srgb, var(--primary-color) 45%, transparent); }
.sw[aria-checked="true"] .track::after { left: 20px; background: var(--primary-color); }
@media (prefers-reduced-motion: reduce) { .track::after { transition: none; } }
/* Week program editor */
.tabs { display: flex; flex-wrap: wrap; gap: 6px; }
.tabs button { min-height: 36px; padding: 0 14px; border-radius: 999px; border: 0; background: var(--soft); font-size: 13px; }
.tabs button[aria-pressed="true"] { background: var(--primary-color); color: var(--text-primary-color, #fff); font-weight: 600; }
.week button.dayname { border: 0; background: none; padding: 0; font-size: 13px; min-height: 30px; }
.week button.day { border: 0; padding: 0; width: 100%; }
.week .picked { outline: 2px solid var(--primary-color); outline-offset: 2px; }
.blocks { display: flex; flex-direction: column; container-type: inline-size; }
/* Narrow: time on the first line, temperature below it. Wide: one line. */
.block { display: grid; grid-template-columns: 44px minmax(0, 1fr) auto; grid-template-areas: "from until rm" ". tctl ."; align-items: center; gap: 6px 8px; padding: 8px 0; font-size: 14px; }
.block + .block { border-top: 1px solid var(--divider-color); }
.block .from { grid-area: from; color: var(--muted); }
.block .until { grid-area: until; display: flex; align-items: center; gap: 8px; min-width: 0; }
.block .tctl { grid-area: tctl; display: flex; align-items: center; gap: 8px; }
.block .rm { grid-area: rm; display: flex; min-width: 36px; }
.block .temp { width: 56px; text-align: center; font-weight: 600; }
.block input[type="time"].field { flex: 0 1 132px; width: 132px; min-width: 0; }
.block .end { padding-left: 11px; }
@container (min-width: 440px) {
  .block { grid-template-columns: 44px auto minmax(0, 1fr) auto; grid-template-areas: "from until tctl rm"; }
  .block .tctl { justify-self: end; }
}
.small { width: 36px; height: 36px; font-size: 18px; }
.days { display: flex; flex-wrap: wrap; gap: 6px; }
.days button { min-width: 44px; min-height: 36px; border-radius: 8px; border: 0; background: var(--soft); text-align: center; font-size: 13px; }
.days button[aria-pressed="true"] { background: color-mix(in srgb, var(--primary-color) 20%, transparent); color: var(--primary-color); font-weight: 600; }
.go { border: 0; background: var(--primary-color); color: var(--text-primary-color, #fff); border-radius: 10px; padding: 8px 16px; min-height: 44px; font-weight: 600; }
.box { border: 1px solid var(--divider-color); border-radius: 10px; padding: 12px 14px; display: flex; flex-direction: column; gap: 10px; }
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
/* History */
[data-hist] { cursor: pointer; }
.plain { border: 0; background: none; padding: 0; } .plain svg { vertical-align: -2px; margin-left: 4px; }
.pill.open { border: 0; min-height: 36px; padding: 0 14px; }
dialog { width: min(760px, calc(100vw - 24px)); max-width: none; max-height: calc(100vh - 24px); padding: 0; overflow: auto; overscroll-behavior: contain;
  color: var(--primary-text-color); background: var(--card-background-color, #fff); border: 1px solid var(--divider-color); border-radius: var(--ha-card-border-radius, 12px);
  --s-actual: #f47230; --s-target: #257de0; --s-valve: #00b894; }
:host([dark]) dialog { --s-actual: #e76624; --s-target: #338ced; --s-valve: #00a888; }
dialog::backdrop { background: rgba(0,0,0,.5); }
.hist { display: flex; flex-direction: column; gap: 14px; padding: 16px 20px 20px; outline: none; }
.hist .head { align-items: center; } .hist .head b { font-size: 18px; } .hist .icon { margin: -6px -12px -6px 0; }
.readout { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 20px; font-size: 14px; }
.readout > * { white-space: nowrap; } .readout time { min-width: 80px; color: var(--muted); }
.readout i { display: inline-block; width: 14px; height: 3px; border-radius: 2px; vertical-align: middle; margin-right: 6px; }
.plot { min-height: 306px; touch-action: pan-y; border-radius: 6px; } .plot:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
.plot svg { display: block; } .plot text { font-size: 12px; fill: var(--muted); }
.plot .gridline { stroke: var(--divider-color); stroke-width: 1; } .plot .cursor { stroke: var(--muted); stroke-width: 1; }
.plot .line { fill: none; stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round; }
.plot circle { stroke: var(--card-background-color, #fff); stroke-width: 2; }
`;

const escapeHtml = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]
  );

const WEEKDAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"];
const GEAR = `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>`;

const TREND = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18M7 15l4-5 4 3 5-7"/></svg>`;
const CLOSE = `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>`;
const HISTORY_HOURS = [24, 72, 168];
const HOUR = 3600000;

const toMinutes = (value) => {
  const [h, m] = String(value).split(":");
  return Number(h) * 60 + Number(m);
};
const hhmm = (minutes) => `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;
const half = (value) => Math.round(value * 2) / 2;
const clamp = (value, low, high) => Math.min(high, Math.max(low, value));

/* The gapless blocks [start, end, temperature] of a day of a CCU week
   program, like core/schedule.py. */
function dayBlocks(schedule, index) {
  const day = schedule?.[WEEKDAYS[index]];
  if (!day || day.base_temperature === undefined) return [];
  const base = Number(day.base_temperature);
  const periods = (day.periods || [])
    .map((p) => [toMinutes(p.starttime), toMinutes(p.endtime), Number(p.temperature)])
    .sort((a, b) => a[0] - b[0]);
  const raw = [];
  let position = 0;
  for (let [start, end, t] of periods) {
    start = Math.max(start, position);
    if (end <= start) continue;
    if (start > position) raw.push([position, start, base]);
    raw.push([start, end, t]);
    position = end;
  }
  if (position < 1440) raw.push([position, 1440, base]);
  return merged(raw);
}

function merged(blocks) {
  const result = [];
  for (const block of blocks) {
    const last = result[result.length - 1];
    if (last && last[2] === block[2]) last[1] = block[1];
    else result.push([...block]);
  }
  return result;
}

/* Recorded states as [time, value], only the changes. null is a gap. */
function historyPoints(rows, read) {
  const points = [];
  for (const row of rows ?? []) {
    const number = parseFloat(read(row));
    const value = Number.isFinite(number) ? number : null;
    if (!points.length || points[points.length - 1][1] !== value) points.push([row.lu * 1000, value]);
  }
  return points;
}

const valueAt = (points, time) => points.findLast((point) => point[0] <= time)?.[1] ?? null;

/* A value holds until the next one, so the line has steps. Returns the line
   and the area below it. With "slope" (ms) the line runs to the next value
   instead of jumping, for a quantity that changes gradually. It starts at
   most that long before, so that a constant value stays level. */
function linePath(points, end, x, y, bottom, slope = 0) {
  let line = "";
  let area = "";
  let drawing = false;
  points.forEach(([time, value], i) => {
    if (value === null) {
      if (drawing) area += `V${bottom}Z`;
      drawing = false;
      return;
    }
    const next = points[i + 1];
    const until = next?.[0] ?? end;
    const hold = slope && next && next[1] !== null ? Math.max(time, until - slope) : until;
    const from = x(time).toFixed(1);
    const at = `${from} ${y(value).toFixed(1)}H${x(hold).toFixed(1)}`;
    line += `${drawing ? "L" : "M"}${at}`;
    area += drawing ? `L${at}` : `M${from} ${bottom}L${at}`;
    drawing = true;
  });
  if (drawing) area += `V${bottom}Z`;
  return { line, area };
}

class HmipThermostateCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    // The dialog is not part of what every update draws again.
    this._root = document.createElement("div");
    this._dialog = document.createElement("dialog");
    this.shadowRoot.append(this._root, this._dialog);
    this._histListen();
    this._room = null;
    this._flipped = new Set();
    this._pending = {};
    this._timers = {};
    this._tab = {};
    this._sched = null;
    this._fill = null;
    this.shadowRoot.addEventListener("click", (event) => {
      if (this._own(event.target)) return;
      const action = event.target.closest("[data-do]");
      if (action) this._act(action);
      const target = event.target.closest("[data-room],[data-back]");
      if (!target) {
        const card = event.target.closest("[data-hist]");
        // Not when a tap just misses − or +.
        if (card && !event.target.closest(".set")) this._histOpen(card.dataset.hist);
        return;
      }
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
        if (target.dataset.fold) this._folds[target.dataset.fold] = target.open;
      },
      true
    );
    this.shadowRoot.addEventListener("input", ({ target }) => {
      if (target.dataset.draft) this._draft[target.dataset.draft] = target.value;
    });
    this.shadowRoot.addEventListener("change", ({ target }) => {
      if (target.dataset.schedEnd !== undefined) this._setEnd(Number(target.dataset.schedEnd), target);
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

  _send(message, done) {
    this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/room`, ...message }).then(
      () => {
        done?.();
        this._setFailed(null);
      },
      () => {
        done?.();
        this._setFailed(message.room_id);
      }
    );
  }

  /* Buttons of the compact card and of the week program editor. */
  _own(element) {
    const button = element.closest("[data-flip],[data-switch],[data-step],[data-sched]");
    if (!button) return false;
    const { flip, switch: key, step, sched } = button.dataset;
    if (flip !== undefined) {
      if (this._flipped.has(flip)) this._flipped.delete(flip);
      else this._flipped.add(flip);
      this._render();
      this.shadowRoot.querySelector(`[data-flip="${CSS.escape(flip)}"]`)?.focus({ preventScroll: true });
    } else if (key !== undefined) {
      this._send({ action: "set_switch", room_id: button.dataset.roomId, key, on: button.dataset.on === "true" });
    } else if (step !== undefined) {
      this._nudge(button.dataset.roomId, Number(step));
    } else if (sched !== undefined) {
      this._schedAct(sched, button);
    }
    return true;
  }

  /* − and + of the compact card: a manual override, sent once the
     tapping stops. */
  _nudge(roomId, delta) {
    const room = this._data?.rooms[roomId];
    if (!room) return;
    const low = Math.max(room.limits.min ?? 5, 5);
    const high = Math.min(room.limits.max ?? 30, 30);
    const base = this._pending[roomId] ?? room.target ?? room.plan ?? 20;
    this._pending[roomId] = clamp(half(base + delta), low, high);
    this._render();
    clearTimeout(this._timers[roomId]);
    this._timers[roomId] = setTimeout(() => {
      const temperature = this._pending[roomId];
      this._send({ action: "set_override", room_id: roomId, temperature }, () => {
        if (this._pending[roomId] === temperature) delete this._pending[roomId];
      });
    }, 1500);
  }

  _program(message, ok, fail) {
    this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/program`, ...message }).then(ok, fail);
  }

  _source(room, profile) {
    return profile === "P4" ? room.p4 : room.p1;
  }

  _schedAct(what, button) {
    const roomId = button.dataset.roomId ?? this._sched?.roomId ?? this._fill?.roomId;
    const room = this._data?.rooms[roomId];
    if (!room) return;
    const ed = this._sched;
    const i = Number(button.dataset.i);
    const d = Number(button.dataset.d);
    if (what === "tab") {
      this._tab[roomId] = button.dataset.p;
      if (ed?.roomId === roomId) this._sched = null;
    } else if (what === "day") {
      const day = Number(button.dataset.day);
      const profile = button.dataset.p;
      if (ed?.roomId === roomId && ed.day === day && ed.profile === profile) this._sched = null;
      else
        this._sched = {
          roomId, profile, day, copy: [], busy: false, error: false,
          blocks: dayBlocks(this._source(room, profile), day).map((b) => [...b]),
        };
    } else if (what === "temp" && ed) {
      ed.blocks[i][2] = clamp(half(ed.blocks[i][2] + d), 5, 30);
    } else if (what === "remove" && ed && ed.blocks.length > 1) {
      if (i > 0) ed.blocks[i - 1][1] = ed.blocks[i][1];
      else ed.blocks[1][0] = 0;
      ed.blocks.splice(i, 1);
    } else if (what === "split" && ed && ed.blocks.length < 13) {
      let longest = 0;
      ed.blocks.forEach((b, n) => {
        if (b[1] - b[0] > ed.blocks[longest][1] - ed.blocks[longest][0]) longest = n;
      });
      const [start, end, t] = ed.blocks[longest];
      const middle = start + Math.round((end - start) / 2 / 15) * 15;
      if (middle > start && middle < end) ed.blocks.splice(longest, 1, [start, middle, t], [middle, end, t]);
    } else if (what === "copy" && ed) {
      const day = Number(button.dataset.day);
      ed.copy = ed.copy.includes(day) ? ed.copy.filter((x) => x !== day) : [...ed.copy, day];
    } else if (what === "discard") {
      this._sched = null;
    } else if (what === "save" && ed && !ed.busy) {
      const source = this._source(room, ed.profile);
      const week = [0, 1, 2, 3, 4, 5, 6].map((day) =>
        merged(day === ed.day || ed.copy.includes(day) ? ed.blocks : dayBlocks(source, day))
      );
      ed.busy = true;
      ed.error = false;
      this._program(
        { room_id: roomId, profile: ed.profile, week },
        () => {
          if (this._sched === ed) this._sched = null;
          this._render();
        },
        () => {
          ed.busy = false;
          ed.error = true;
          this._render();
        }
      );
    } else if (what === "fill-open") {
      this._fill = { roomId, delta: 2, busy: false, error: false };
    } else if (what === "fill-delta" && this._fill) {
      this._fill.delta = clamp(half(this._fill.delta + d), -5, 10);
    } else if (what === "fill-cancel") {
      this._fill = null;
    } else if (what === "fill-go" && this._fill && !this._fill.busy) {
      const fill = this._fill;
      fill.busy = true;
      fill.error = false;
      this._program(
        { room_id: roomId, profile: "P4", delta: fill.delta },
        () => {
          if (this._fill === fill) this._fill = null;
          this._tab[roomId] = "P4";
          this._render();
        },
        () => {
          fill.busy = false;
          fill.error = true;
          this._render();
        }
      );
    }
    this._render();
  }

  /* End of a period typed in the editor: the next period starts there. */
  _setEnd(index, input) {
    const blocks = this._sched?.blocks;
    input.blur();
    if (!blocks?.[index + 1] || !input.value) return this._render();
    const wanted = Math.round(toMinutes(input.value) / 5) * 5;
    const end = clamp(wanted, blocks[index][0] + 5, blocks[index + 1][1] - 5);
    blocks[index][1] = end;
    blocks[index + 1][0] = end;
    this._html = null;
    this._render();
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
    this._dialog.close();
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
        this._histLive();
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
    const persons = room.reason_params.persons;
    const key = persons && TEXTS.en[`reason_${room.reason}_persons`]
      ? `reason_${room.reason}_persons`
      : `reason_${room.reason}`;
    const text = this._t(key, {
      persons,
      plan: this._num(room.plan),
      device: this._num(room.device_target),
      value: this._num(room.reason_params.value, room.reason_params.relative ? "K" : ""),
      until: room.reason_params.until?.slice(11, 16),
      stage: room.reason_params.stage,
    });
    // The energy management may still add on top, e.g. while away.
    const surplus = room.reason_params.surplus;
    if (!surplus) return text;
    const extra = surplus.stage
      ? this._t("reason_add_surplus_stage", { stage: surplus.stage })
      : this._t("reason_add_surplus", {
          value: (surplus.value > 0 ? "+" : "") + this._num(surplus.value, "K"),
        });
    return `${text} · ${extra}`;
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
    const selector = focused?.dataset.key
      ? `[data-key="${CSS.escape(focused.dataset.key)}"]`
      : focused?.dataset.room
      ? `[data-room="${CSS.escape(focused.dataset.room)}"]`
      : focused && "back" in focused.dataset
        ? "[data-back]"
        : focused?.matches("summary")
          ? `[data-fold="${focused.parentElement.dataset.fold}"] > summary`
          : null;
    this._html = html;
    this._root.innerHTML = html;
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

  /* Edge: why the target differs from the plan. Background: how hard the
     valves work, or without valves how far the room is from its target. */
  _marks(room) {
    const reason = room.reason;
    const kind = reason.split("_")[0];
    let edge = "";
    if (["no_data", "plan_missing", "off"].includes(reason)) edge = "bad";
    else if (["manual", "override", "party"].includes(kind)) edge = "man";
    else if (kind === "window") edge = "win";
    else if (room.target != null && room.plan != null && Math.abs(room.target - room.plan) >= 0.05)
      edge = room.target < room.plan ? "down" : "up";
    const cooling = room.mode === "cooling" && room.cooling;
    const valve = this._hasValve(room) && room.valves.max != null ? room.valves.max : null;
    let level = 0;
    if (["no_data", "off", "cooling_off"].includes(reason)) level = 0;
    else if (valve !== null) level = valve >= 60 ? 2 : valve >= 5 ? 1 : 0;
    else if (room.target != null && room.temperature.result != null) {
      const gap = cooling ? room.temperature.result - room.target : room.target - room.temperature.result;
      level = gap >= 1.5 ? 2 : gap >= 0.3 ? 1 : 0;
    }
    const heat = level ? `${cooling ? "cool" : "heat"}${level}` : "";
    return { css: `${edge ? `marked edge-${edge}` : ""} ${heat}`, doing: this._t(heat ? `act_${heat}` : "act_idle"), valve };
  }

  _doing(room, marks) {
    const valve =
      marks.valve !== null
        ? ` · ${this._t(room.valves.single ? "valve" : "valve_max")} ${this._num(marks.valve, "%", 0)}`
        : "";
    return `<span class="doing"><b>${marks.doing}</b>${valve}</span>`;
  }

  _vbar(marks) {
    if (marks.valve === null) return "";
    return `<span class="vbar" aria-hidden="true"><i style="width:${clamp(marks.valve, 0, 100)}%"></i></span>`;
  }

  _tag(room) {
    const kind = room.reason.split("_")[0];
    const manual = ["manual", "override", "party"].includes(kind);
    const css = manual
      ? "man"
      : kind === "window"
        ? "win"
        : { no_data: "bad", plan_missing: "bad", off: "bad", vacation: "down" }[room.reason] ??
          (kind === "presence" ? (room.reason === "presence_preheat" ? "up" : "down") : kind === "surplus" ? "up" : "");
    return `<span class="tag ${css}">${this._t(`tag_${room.reason}`)}</span>`;
  }

  _tile(room) {
    const marks = this._marks(room);
    const tags = [this._tag(room)];
    if (room.panels.length === 1) tags.push(`<span class="tag">${this._t("tag_panels_one")}</span>`);
    else if (room.panels.length)
      tags.push(`<span class="tag">${this._t("tag_panels", { n: room.panels.length })}</span>`);
    return `<button class="room ${marks.css}" data-room="${escapeHtml(room.id)}">
      <span class="head"><b>${escapeHtml(room.name)}</b><span class="code">${escapeHtml(room.code)}</span></span>
      <span class="vals"><span class="ist">${this._deg(room.temperature.result)}</span>
        <span class="soll">${this._t("target")} <b>${this._deg(room.target)}</b> · ${this._num(room.humidity.result, "%", 0)}</span></span>
      <span class="why">${this._reason(room)}</span>
      ${this._doing(room, marks)}
      <span class="tags">${tags.join("")}</span>${this._vbar(marks)}</button>`;
  }

  /* Compact card: what is needed every day in front, the switches of the
     room behind the gear. */
  _face(room) {
    if (this._flipped.has(room.id)) return this._backside(room);
    const marks = this._marks(room);
    const id = escapeHtml(room.id);
    const target = this._pending[room.id] ?? room.target;
    const chips = [
      `${this._t("humidity")} ${this._num(room.humidity.result, "%", 0)}`,
      `${this._t("dew")} ${this._deg(room.dew_point?.value)}`,
    ];
    const step = (delta, label, sign) =>
      `<button class="round" data-step="${delta}" data-room-id="${id}" data-key="step-${id}-${delta}" aria-label="${this._t(label)}">${sign}</button>`;
    return `<div class="room face ${marks.css}" data-hist="${id}">
      <div class="head"><b>${escapeHtml(room.name)}</b><span class="tags">${this._tag(room)}
        <span class="code">${escapeHtml(room.code)}</span></span>
        <button class="icon" data-flip="${id}" aria-label="${this._t("settings")}">${GEAR}</button></div>
      <div class="dial"><button class="plain" data-hist="${id}" data-key="hist-${id}" aria-haspopup="dialog" aria-label="${this._t("actual")} ${this._deg(room.temperature.result)}, ${this._t("history_open")}"><small>${this._t("actual")}${TREND}</small><span class="ist">${this._deg(room.temperature.result)}</span></button>
        <div class="set">${step(-0.5, "lower", "−")}<div><small>${this._t("target")}</small><b>${this._deg(target)}</b></div>${step(0.5, "higher", "+")}</div></div>
      <span class="why">${this._reason(room)}</span>
      <div class="chips">${chips.map((c) => `<span>${c}</span>`).join("")}</div>
      ${this._doing(room, marks)}
      <div class="quick">
        <button data-switch="automatic" data-room-id="${id}" data-on="${!room.automatic}" data-key="auto-${id}" aria-pressed="${room.automatic}">${this._t("automatic")}</button>
        <button data-room="${id}">${this._t("details")}</button></div>
      ${this._failed === room.id ? `<p class="failed" role="alert" style="padding:0">${this._t("failed")}</p>` : ""}
      ${this._vbar(marks)}</div>`;
  }

  _backside(room) {
    const id = escapeHtml(room.id);
    const toggle = (key, on, show = true) =>
      show
        ? `<button class="sw" role="switch" aria-checked="${Boolean(on)}" data-switch="${key}" data-room-id="${id}" data-on="${!on}" data-key="sw-${id}-${key}">
            <span>${this._t(`sw_${key}`)}<small>${this._t(`sw_${key}_hint`)}</small></span><span class="track"></span></button>`
        : "";
    const options = ["off", "always", "day"].map(
      (mode) => `<option value="${mode}" ${mode === room.raise_mode ? "selected" : ""}>${this._t(`raise_${mode}`)}</option>`
    );
    return `<div class="room face">
      <div class="head"><b>${this._t("settings")} · ${escapeHtml(room.name)}</b>
        <button class="icon" data-flip="${id}" aria-label="${this._t("back")}">${GEAR}</button></div>
      <div>${toggle("write", room.write)}${toggle("absence", room.absence)}${toggle("humidity", room.humidity_switch)}
        ${toggle("cooling", room.cooling_switch)}${toggle("panel_sync", room.panel_sync, room.panels.length)}
        ${toggle("offset_write", room.offset_switch, room.control_thermostat)}</div>
      <label class="row"><span>${this._t("raise")}</span>
        <select class="field" data-raise="${id}">${options.join("")}</select></label>
      <p>${this._t("room_settings")}</p>
      ${this._failed === room.id ? `<p class="failed" role="alert" style="padding:0">${this._t("failed")}</p>` : ""}</div>`;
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
    const marks = this._marks(room);
    const id = escapeHtml(room.id);
    return `${back ? `<button class="back" data-back>← ${back}</button>` : ""}
      <header class="panel ${marks.css}" data-hist="${id}">
        <div class="head"><h1>${escapeHtml(room.name)}</h1><span class="tags" style="align-items:center"><span class="code">${escapeHtml(room.code)}</span>
          <button class="pill open" data-hist="${id}" data-key="hist-${id}" aria-haspopup="dialog">${this._t("history")}</button></span></div>
        <div class="figures">
          ${big.map(([k, v, css]) => `<div class="${css}"><small>${k}</small><b>${v}</b></div>`).join("")}
          <div class="side">${small.map(([k, v]) => `<span>${k} <b>${v}</b></span>`).join("")}</div>
        </div>
        ${this._chain(room)}
        <span class="doing"><b>${marks.doing}</b></span>
        <div class="tags">${status.join("")}</div></header>
      <div class="cols"><div>${this._week(room)}</div>
      <div>${this._edit(room)}${this._raise(room)}${this._presence(room)}${this._sensors(room)}${this._more(room)}</div></div>`;
  }

  /* --- History ---------------------------------------------------------- */

  _histListen() {
    const dialog = this._dialog;
    dialog.addEventListener("click", (event) => {
      event.stopPropagation();
      const button = event.target.closest("button");
      // The dialog itself is only hit outside of its content.
      if (event.target === dialog || button?.dataset.close !== undefined) dialog.close();
      else if (button?.dataset.hours) this._histLoad(Number(button.dataset.hours));
    });
    dialog.addEventListener("close", () => {
      const roomId = this._hist?.roomId;
      this._hist = null;
      this._histSize.disconnect();
      if (roomId) this._root.querySelector(`button[data-hist="${CSS.escape(roomId)}"]`)?.focus({ preventScroll: true });
    });
    const move = (event) => {
      const hist = this._hist;
      if (!hist?.toTime || !event.target.closest(".plot")) return;
      hist.cursor = hist.toTime(event.clientX - dialog.querySelector(".plot").getBoundingClientRect().left);
      this._histCursor();
    };
    dialog.addEventListener("pointermove", move);
    dialog.addEventListener("pointerdown", move);
    dialog.addEventListener("pointerout", (event) => {
      const plot = event.target.closest(".plot");
      if (!this._hist || !plot || plot.contains(event.relatedTarget) || event.pointerType === "touch") return;
      this._hist.cursor = null;
      this._histCursor();
    });
    dialog.addEventListener("keydown", (event) => {
      const hist = this._hist;
      if (!hist?.toTime || !event.target.matches(".plot")) return;
      const step = (hist.hours * HOUR) / 96;
      const now = hist.cursor ?? hist.end;
      const next = { ArrowLeft: now - step, ArrowRight: now + step, Home: hist.start, End: hist.end }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      hist.cursor = next >= hist.end ? null : Math.max(next, hist.start);
      this._histCursor();
    });
    this._histSize = new ResizeObserver(() => this._histDraw());
  }

  /* The sensors "target" and "valve" of a room, whatever they are named. */
  _histEntity(roomId, key) {
    const { entities, devices } = this._hass;
    return Object.values(entities ?? {}).find(
      (entity) =>
        entity.platform === DOMAIN &&
        entity.translation_key === key &&
        entity.entity_id.startsWith("sensor.") &&
        devices?.[entity.device_id]?.identifiers?.some(([domain, id]) => domain === DOMAIN && id === roomId)
    )?.entity_id;
  }

  _histOpen(roomId) {
    const room = this._data?.rooms[roomId];
    if (!room || this._dialog.open) return;
    this._hist = { roomId };
    const title = `${this._t("history")} · ${room.name}`;
    this._dialog.setAttribute("aria-label", title);
    this._dialog.innerHTML = `<div class="hist" tabindex="-1" autofocus>
      <div class="head"><b>${escapeHtml(title)}</b><button class="icon" data-close aria-label="${this._t("history_close")}">${CLOSE}</button></div>
      <div class="tabs">${HISTORY_HOURS.map((h) => `<button data-hours="${h}">${this._t(`history_${h}`)}</button>`).join("")}</div>
      <div class="readout"></div>
      <div class="plot"></div></div>`;
    this._dialog.showModal();
    this._histSize.observe(this._dialog.querySelector(".plot"));
    this._histLoad(this._histHours ?? HISTORY_HOURS[0]);
  }

  async _histLoad(hours) {
    this._histHours = hours;
    const end = Date.now();
    const hist = { roomId: this._hist.roomId, hours, end, start: end - hours * HOUR, cursor: null };
    this._hist = hist;
    for (const button of this._dialog.querySelectorAll("[data-hours]"))
      button.setAttribute("aria-pressed", Number(button.dataset.hours) === hours);
    this._histDraw();
    const target = this._histEntity(hist.roomId, "target");
    const valve = this._histEntity(hist.roomId, "valve");
    let series = null;
    try {
      const rows = target || valve
        ? await this._hass.connection.sendMessagePromise({
            type: "history/history_during_period",
            start_time: new Date(hist.start).toISOString(),
            entity_ids: [target, valve].filter(Boolean),
            // The room temperature is an attribute of the target sensor.
            significant_changes_only: false,
            minimal_response: false,
          })
        : {};
      // Home Assistant may show °F, the card always shows °C. Only the state
      // is converted, the attribute is not.
      const celsius = (row) => (row.a?.unit_of_measurement === "°F" ? ((parseFloat(row.s) - 32) * 5) / 9 : row.s);
      series = {
        actual: historyPoints(rows[target], (row) => row.a?.room_temperature),
        target: historyPoints(rows[target], celsius),
        valve: historyPoints(rows[valve], (row) => row.s),
      };
    } catch {
      hist.failed = true;
    }
    // Closed or another period chosen in the meantime
    if (this._hist !== hist) return;
    hist.series = series;
    this._histLive();
    this._histDraw();
  }

  /* Continue the lines with what the card shows now. */
  _histLive() {
    const hist = this._hist;
    const room = hist && this._data?.rooms[hist.roomId];
    if (!room || !hist.series) return;
    hist.end = Date.now();
    hist.start = hist.end - hist.hours * HOUR;
    const now = { actual: room.temperature.result, target: room.target, valve: room.valves?.max };
    for (const [key, points] of Object.entries(hist.series)) {
      const value = now[key] ?? null;
      const last = points[points.length - 1];
      if (last ? last[1] !== value : value !== null) points.push([hist.end, value]);
    }
    this._histDraw();
  }

  /* Date and time as set in the Home Assistant profile. */
  _histFormat(options) {
    const { locale, config } = this._hass;
    return new Intl.DateTimeFormat(this._language, {
      timeZone: locale?.time_zone === "server" ? config?.time_zone : undefined,
      hour12: { 12: true, 24: false }[locale?.time_format],
      ...options,
    });
  }

  _histDraw() {
    const hist = this._hist;
    const plot = this._dialog.querySelector(".plot");
    const width = Math.floor(plot?.clientWidth ?? 0);
    if (!hist || !width) return;
    hist.toTime = null;
    const { series, start, end } = hist;
    const shown = series && Object.values(series).some((points) => points.some((point) => point[1] !== null));
    if (!shown) {
      const text = hist.failed ? "history_failed" : series ? "history_empty" : "loading";
      plot.innerHTML = `<p role="status">${this._t(text)}</p>`;
      for (const name of ["tabindex", "role"]) plot.removeAttribute(name);
      this._dialog.querySelector(".readout").innerHTML = "";
      return;
    }
    const hasValve = series.valve.some((point) => point[1] !== null);
    const left = 40;
    const right = width - (hasValve ? 40 : 18);
    const top = 28;
    const bottom = 280;
    const x = (time) => left + clamp((time - start) / (end - start), 0, 1) * (right - left);

    // Four steps on both axes, so that they share their lines: temperature
    // on the left, never finer than half a degree, valve 0 to 100 % on the right.
    const values = [...series.actual, ...series.target].map((point) => point[1]).filter((v) => v !== null);
    const low = Math.min(...(values.length ? values : [20])) - 0.1;
    const high = Math.max(...(values.length ? values : [20])) + 0.1;
    const step = [0.5, 1, 2, 5, 10, 20].find((s) => Math.ceil(high / s) - Math.floor(low / s) <= 4) ?? 50;
    const spare = 4 - (Math.ceil(high / step) - Math.floor(low / step));
    const from = (Math.floor(low / step) - Math.floor(spare / 2)) * step;
    const yTemp = (value) => bottom - ((value - from) / (4 * step)) * (bottom - top);
    const yValve = (value) => bottom - (clamp(value, 0, 100) / 100) * (bottom - top);

    let grid = `<text x="${left - 8}" y="12" text-anchor="end">°C</text>`;
    if (hasValve) grid += `<text x="${width}" y="12" text-anchor="end">${this._t("valve")} %</text>`;
    for (let i = 0; i <= 4; i++) {
      const y = bottom - (i / 4) * (bottom - top);
      grid += `<line class="gridline" x1="${left}" x2="${right}" y1="${y}" y2="${y}"/>
        <text x="${left - 8}" y="${y + 4}" text-anchor="end">${this._num(from + i * step, "", step < 1 ? 1 : 0)}</text>`;
      if (hasValve) grid += `<text x="${right + 8}" y="${y + 4}">${i * 25}</text>`;
    }

    // Time axis on full hours of the time zone, or on midnight
    const every = hist.hours > 24 ? 24 : width < 480 ? 6 : 3;
    const clock = this._histFormat({ hour: "2-digit", minute: "2-digit", hour12: undefined, hourCycle: "h23" });
    const label = this._histFormat(every === 24 ? { weekday: "short", day: "numeric" } : { hour: "2-digit", minute: "2-digit" });
    for (let time = Math.ceil(start / (HOUR / 4)) * (HOUR / 4); time < end; time += HOUR / 4) {
      const parts = Object.fromEntries(clock.formatToParts(time).map((part) => [part.type, Number(part.value)]));
      if (parts.minute !== 0 || parts.hour % every) continue;
      const at = x(time).toFixed(1);
      grid += `<line class="gridline" x1="${at}" x2="${at}" y1="${bottom}" y2="${bottom + 5}"/>
        <text x="${at}" y="${bottom + 20}" text-anchor="middle">${escapeHtml(label.format(time))}</text>`;
    }

    // The valve is a quiet area behind the two temperature lines.
    const valve = hasValve ? linePath(series.valve, end, x, yValve, bottom) : null;
    const area = valve
      ? `<path style="fill:var(--s-valve);opacity:.16" d="${valve.area}"/><path class="line" style="stroke:var(--s-valve);stroke-width:1;opacity:.7" d="${valve.line}"/>`
      : "";
    const line = (key, slope) =>
      `<path class="line" style="stroke:var(--s-${key})" d="${linePath(series[key], end, x, yTemp, bottom, slope).line}"/>`;
    plot.innerHTML = `<svg width="${width}" height="${bottom + 26}" aria-hidden="true">${grid}${area}${line("target")}${line("actual", HOUR / 4)}<g></g></svg>`;
    plot.tabIndex = 0;
    plot.setAttribute("role", "slider");
    plot.setAttribute("aria-label", this._t("history"));
    plot.setAttribute("aria-valuemin", 0);
    plot.setAttribute("aria-valuemax", hist.hours * 60);
    hist.toTime = (px) => clamp(start + ((px - left) / (right - left)) * (end - start), start, end);
    hist.marks = { x, top, bottom, y: { target: yTemp, actual: yTemp, ...(hasValve ? { valve: yValve } : {}) } };
    this._histCursor();
  }

  /* The line under the pointer and the values there, else those of now. */
  _histCursor() {
    const hist = this._hist;
    const plot = this._dialog.querySelector(".plot");
    const { x, top, bottom, y } = hist.marks;
    const time = clamp(hist.cursor ?? hist.end, hist.start, hist.end);
    const when =
      hist.cursor === null
        ? this._t("history_now")
        : this._histFormat({ hour: "2-digit", minute: "2-digit", weekday: hist.hours > 24 ? "short" : undefined }).format(time);
    const at = x(time).toFixed(1);
    let dots = hist.cursor === null ? "" : `<line class="cursor" x1="${at}" x2="${at}" y1="${top}" y2="${bottom}"/>`;
    const items = [];
    for (const [key, scale] of Object.entries(y)) {
      const value = valueAt(hist.series[key], time);
      if (value !== null) dots += `<circle cx="${at}" cy="${scale(value).toFixed(1)}" r="5" style="fill:var(--s-${key})"/>`;
      items.push([key, `${this._t(key)} `, key === "valve" ? this._num(value, "%", 0) : this._deg(value)]);
    }
    plot.querySelector("g").innerHTML = dots;
    this._dialog.querySelector(".readout").innerHTML =
      `<time>${escapeHtml(when)}</time>` +
      items.map(([key, name, value]) => `<span><i style="background:var(--s-${key})"></i>${name}<b>${value}</b></span>`).join("");
    plot.setAttribute("aria-valuenow", Math.round((time - hist.start) / 60000));
    plot.setAttribute("aria-valuetext", `${when}: ${items.map(([, name, value]) => name + value).join(", ")}`);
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
      [this._t("heating"), room.heating_type ? this._t(`heating_${room.heating_type}`) : ""],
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

  _dayName(day) {
    // 2024-01-01 was a Monday
    return new Intl.DateTimeFormat(this._language, { weekday: "short", timeZone: "UTC" }).format(
      new Date(Date.UTC(2024, 0, 1 + day))
    );
  }

  _today() {
    return (new Date(`${this._data.time.slice(0, 10)}T12:00:00Z`).getUTCDay() + 6) % 7;
  }

  _cells(blocks, profile, low, span) {
    const [color, light, text] = profile === "P4" ? ["#1c7ed6", "#e7f5ff", "#08243f"] : ["#f08c00", "#fff3e0", "#3d1d00"];
    return blocks
      .map(([start, end, t]) => {
        const share = Math.round((25 + (75 * (t - low)) / span));
        const label = end - start >= 60 ? `${this._num(t)}°` : "";
        return `<span style="flex:${end - start} 1 0;color:${text};background:color-mix(in srgb, ${color} ${share}%, ${light})" title="${this._deg(t)}">${label}</span>`;
      })
      .join("");
  }

  /* The week program P1 (or P4 for cooling): shown, and edited day by day. */
  _week(room) {
    const id = escapeHtml(room.id);
    const both = room.cooling_switch;
    const active = room.cooling ? "P4" : "P1";
    const profile = both ? (this._tab[room.id] ?? active) : "P1";
    const ed = this._sched?.roomId === room.id && this._sched.profile === profile ? this._sched : null;
    const source = this._source(room, profile);
    let week = source ? [0, 1, 2, 3, 4, 5, 6].map((day) => dayBlocks(source, day)) : null;
    // Without a stored P1 the plan in use is still worth showing.
    if (!week?.every((d) => d.length) && profile === active && room.week.every((d) => d.length)) week = room.week;
    const title = this._t("fold_schedule", { p: profile });
    const tabs = both
      ? `<div class="tabs">${["P1", "P4"]
          .map(
            (p) =>
              `<button data-sched="tab" data-p="${p}" data-room-id="${id}" data-key="tab-${id}-${p}" aria-pressed="${p === profile}">${this._t(p === "P1" ? "tab_p1" : "tab_p4")}</button>`
          )
          .join("")}</div>`
      : "";
    const fill = both && room.p1 ? this._fillBox(room) : "";
    if (!week?.every((d) => d.length))
      return this._fold("schedule", title, "", `${tabs}<p>${this._t(profile === "P4" ? "no_p4" : "no_schedule")}</p>${fill}`, true);
    const shown = week.map((blocks, day) => (ed && ed.day === day ? ed.blocks : blocks));
    const all = shown.flat().map((b) => b[2]);
    const low = Math.min(...all);
    const span = Math.max(...all) - low || 1;
    // The time of Home Assistant, not of the browser
    const [, hh, mm] = /T(\d\d):(\d\d)/.exec(this._data.time);
    const today = this._today();
    const rows = shown.map((blocks, day) => {
      const marker =
        day === today && profile === active ? `<i class="now" style="left:${((+hh * 60 + +mm) / 14.4).toFixed(2)}%"></i>` : "";
      const picked = ed?.day === day ? "picked" : "";
      const attrs = `data-sched="day" data-day="${day}" data-p="${profile}" data-room-id="${id}"`;
      return `<button class="dayname ${day === today ? "today" : ""}" ${attrs} data-key="dn-${id}-${day}">${this._dayName(day)}</button>
        <button class="day ${picked}" ${attrs} data-key="day-${id}-${day}" aria-label="${this._t("edit_day", { d: this._dayName(day), p: profile })}">${this._cells(blocks, profile, low, span)}${marker}</button>`;
    });
    let next = "";
    if (profile === active) {
      next = this._t("no_next");
      if (room.next_switch) {
        // Wall clock time of Home Assistant
        const at = new Date(`${room.next_switch.at.slice(0, 16)}:00Z`);
        const d = new Intl.DateTimeFormat(this._language, {
          weekday: "short", hour: "2-digit", minute: "2-digit", timeZone: "UTC",
        }).format(at);
        next = this._t("next", { d, t: this._deg(room.next_switch.temperature) });
      }
      next = `<p>${next}</p>`;
    }
    const editor = ed ? this._editor(room, ed) : `<p>${this._t("edit_hint")}</p>`;
    return this._fold("schedule", title, "", `${tabs}${next}
      <div class="week"><span></span><div class="hours">${[0, 6, 12, 18, 24].map((h) => `<span>${h}</span>`).join("")}</div>${rows.join("")}</div>
      ${editor}${fill}`, true);
  }

  _writesTo(room) {
    const n = room.panels.length;
    return this._t(n === 1 ? "writes_panel_one" : n ? "writes_panels" : "writes_group", { n });
  }

  _editor(room, ed) {
    const id = escapeHtml(room.id);
    const temp = (i, d, label, sign) =>
      `<button class="round small" data-sched="temp" data-i="${i}" data-d="${d}" data-key="t-${i}-${d}" aria-label="${this._t(label)}">${sign}</button>`;
    const rows = ed.blocks.map(([start, end, t], i) => {
      const last = i === ed.blocks.length - 1;
      const until = last
        ? '<span class="end">24:00</span>'
        : `<input class="field" type="time" step="300" data-sched-end="${i}" data-key="end-${i}" value="${hhmm(end)}" aria-label="${this._t("until_time")}">`;
      const remove =
        ed.blocks.length > 1
          ? `<button class="round small" data-sched="remove" data-i="${i}" data-key="rm-${i}" aria-label="${this._t("remove")}">×</button>`
          : "";
      return `<div class="block"><span class="from">${hhmm(start)}</span>
        <span class="until"><span>${this._t("until_time")}</span>${until}</span>
        <span class="tctl">${temp(i, -0.5, "colder", "−")}<span class="temp">${this._num(t)}°</span>${temp(i, 0.5, "warmer", "+")}</span>
        <span class="rm">${remove}</span></div>`;
    });
    const days = [0, 1, 2, 3, 4, 5, 6]
      .filter((day) => day !== ed.day)
      .map(
        (day) =>
          `<button data-sched="copy" data-day="${day}" data-key="cp-${day}" aria-pressed="${ed.copy.includes(day)}">${this._dayName(day)}</button>`
      );
    return `<div class="box" data-room-id="${id}"><b>${this._t("edit_day", { d: this._dayName(ed.day), p: ed.profile })}</b>
      <div class="blocks">${rows.join("")}</div>
      ${ed.blocks.length < 13 ? `<div><button class="act" data-sched="split" data-key="split">${this._t("split")}</button></div>` : `<p>${this._t("too_many")}</p>`}
      <div class="body" style="gap:6px"><p>${this._t("copy_to")}</p><div class="days">${days.join("")}</div></div>
      <p>${this._writesTo(room)}</p>
      ${ed.error ? `<p class="failed" role="alert" style="padding:0">${this._t("failed")}</p>` : ""}
      <div class="line"><button class="act" data-sched="discard">${this._t("discard")}</button>
        <button class="go" data-sched="save" ${ed.busy ? "disabled" : ""}>${this._t(ed.busy ? "saving" : "save")}</button></div></div>`;
  }

  /* P4 from P1 with a difference, after a preview. */
  _fillBox(room) {
    const id = escapeHtml(room.id);
    const fill = this._fill?.roomId === room.id ? this._fill : null;
    if (!fill)
      return `<div><button class="act" data-sched="fill-open" data-room-id="${id}" data-key="fill-${id}">${this._t("fill_open")}</button></div>`;
    const today = this._today();
    const low = Math.max(room.limits.min ?? 5, 5);
    const high = Math.min(room.limits.max ?? 30, 30);
    const blocks = merged(dayBlocks(room.p1, today).map(([a, b, t]) => [a, b, clamp(half(t + fill.delta), low, high)]));
    const values = blocks.map((b) => b[2]);
    const span = Math.max(...values) - Math.min(...values) || 1;
    const delta = `${fill.delta > 0 ? "+" : ""}${this._num(fill.delta, "K")}`;
    const step = (d, label, sign) =>
      `<button class="round small" data-sched="fill-delta" data-d="${d}" data-room-id="${id}" data-key="fd-${d}" aria-label="${this._t(label)}">${sign}</button>`;
    return `<div class="box"><b>${this._t("fill_title")}</b><p>${this._t("fill_hint")}</p>
      <div class="line">${this._t("difference")} ${step(-0.5, "colder", "−")}<b>${delta}</b>${step(0.5, "warmer", "+")}</div>
      <p>${this._t("fill_preview", { d: this._dayName(today) })}</p>
      <div class="day">${this._cells(blocks, "P4", Math.min(...values), span)}</div>
      <p>${this._writesTo(room)}</p>
      ${fill.error ? `<p class="failed" role="alert" style="padding:0">${this._t("failed")}</p>` : ""}
      <div class="line"><button class="act" data-sched="fill-cancel" data-room-id="${id}">${this._t("cancel")}</button>
        <button class="go" data-sched="fill-go" data-room-id="${id}" ${fill.busy ? "disabled" : ""}>${this._t(fill.busy ? "saving" : "fill_go")}</button></div></div>`;
  }

  _hasValve(room) {
    return !!room.valves?.items?.length;
  }

  /* Valve opening: with one valve device only its largest value (in the
     header), with several every source and the largest value. */
  _valves(room) {
    const v = room.valves;
    if (!v) return "";
    // Disabled sensors are always named, so that a missing source is no riddle.
    const hint = v.disabled.length
      ? `<p>${escapeHtml(this._t("valve_disabled", { names: v.disabled.join(", ") }))}</p>`
      : "";
    if (!v.items.length) return hint ? `<div><b>${this._t("valves")}</b>${hint}</div>` : "";
    if (v.single) {
      // Several channels of one actuator are still worth a look.
      const only = v.items.find((i) => i.kind !== "group") ?? v.items[0];
      if (only.channels.length < 2)
        return hint ? `<div><div class="row"><b>${this._t("valves")}</b><span>${this._num(v.max, "%", 0)}</span></div>${hint}</div>` : "";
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
    return `<div><div class="row"><b>${this._t("valves")}</b><span>${this._t("max")} ${pct(v.max)}</span></div>${rows}${hint}</div>`;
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
    return this._config?.compact ? 5 : 12;
  }

  getGridOptions() {
    return this._config?.compact ? { columns: 6, min_columns: 4 } : { columns: 12, min_columns: 6 };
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
        return room.id === this._room ? this._detail(room, this._t("less")) : this._face(room);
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
