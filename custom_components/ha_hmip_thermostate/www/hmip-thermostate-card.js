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
    choose_area: "Please choose an area in the card settings.",
    no_room: "No room is set up in this area.",
    conf_area: "Area",
    conf_compact: "Compact: half the height, without the dial",
    reason_plan: "Schedule {plan}",
    reason_plan_holiday_sunday: "{holiday}, Sunday schedule",
    reason_plan_holiday_saturday: "{holiday}, Saturday schedule",
    holiday_holiday: "Public holiday",
    holiday_christmas_eve: "Christmas Eve",
    holiday_new_years_eve: "New Year's Eve",
    reason_manual: "Schedule {plan} · manual at the device {device}",
    reason_off: "Switched off at the device",
    reason_plan_missing: "No readable schedule",
    reason_no_data: "Group reports no values",
    tag_plan: "Schedule",
    tag_plan_holiday_sunday: "Holiday",
    tag_plan_holiday_saturday: "Holiday",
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
    next_holiday: "Next holiday",
    today_holiday: "Holiday today",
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
    reason_override_warmer: "Warmer {value} until {until}",
    reason_override_colder: "Colder {value} until {until}",
    reason_override_hold: "Held at {value}, no schedule",
    reason_presence_manual: "Schedule {plan} · set to away {value}",
    tag_override_warmer: "warmer",
    tag_override_colder: "colder",
    tag_override_hold: "held",
    tag_presence_manual: "away",
    mode_auto: "Automatic",
    mode_heat: "Heating",
    mode_cool: "Cooling",
    mode_off: "Off",
    mode_manual: "Manual",
    mode_warmer: "Warmer",
    mode_colder: "Colder",
    mode_absent: "Away",
    mode_party: "Party",
    mode_vacation: "Vacation",
    mode_title: "Mode · {name}",
    mode_choose: "Mode: {mode}. Choose another",
    mode_group_stay: "Stays until you change it",
    mode_group_back: "Goes back by itself",
    mode_auto_hint: "Follows the schedule, the presence and the energy management",
    mode_heat_hint: "Holds the target, without the schedule",
    mode_heat_no: "Not possible now, the system is cooling",
    mode_cool_hint: "Holds the target, without the schedule",
    mode_cool_no: "Not possible now, this room is not cooling",
    mode_off_hint: "The thermostat is switched off",
    mode_warmer_hint: "+2 K for 3 hours, at most until the next change in the schedule",
    mode_colder_hint: "−2 K for 3 hours, at most until the next change in the schedule",
    mode_absent_hint: "At once, until somebody of this room comes or goes",
    mode_absent_open: "At once, until you end it. This room has no persons",
    mode_party_hint: "Choose temperature and duration",
    mode_vacation_hint: "Choose from and until",
    mode_vacation_plan: "Planned from {from} to {until}",
    mode_vacation_runs: "Until {until}",
    mode_vacation_switch: "Switched on by the switch or the calendar",
    left: "{t} h left",
    until_at: "until {t}",
    ends_presence: "until someone comes or goes",
    ends_absence: "until everybody left",
    ends_open: "until revoked",
    plan_line: "Schedule {plan}°",
    plan_line_next: "Schedule {plan}° · from {t} {next}°",
    plan_would: "Schedule would be {plan}°",
    release_plan: "Release: back to the schedule",
    go_back: "Back to what applied before",
    target_drag: "Move the target",
    off_short: "Off",
    only_shown: "display only",
    party_title: "Party · {name}",
    duration: "Duration",
    hours_short: "{n} h",
    party_ends: "Ends at {t}, then the automatic applies again.",
    vacation_title: "Vacation · {name}",
    from_label: "From",
    until_label: "Until",
    date: "Date",
    time: "Time",
    applies_to: "Applies to",
    whole_house: "Whole house",
    only_room: "Only {name}",
    vacation_note: "The vacation temperature of {t} applies during this time.",
    vacation_end: "Delete vacation",
    vacation_wrong: "The end must be after the start and in the future.",
    apply: "Apply",
    details_title: "Details · {name}",
    felt: "Feels like",
    absolute_short: "Absolute",
    why_title: "Why {t}?",
    log_title: "Last changes by hand",
    log_none: "Nobody has changed anything by hand yet.",
    log_automation: "Automation",
    log_user: "Home Assistant",
    today: "Today",
    yesterday: "Yesterday",
    shading_title: "Recommendation for the blinds",
    shading_do_open: "Leave open.",
    shading_do_closed: "Close.",
    shading_do_shade: "Shade.",
    shading_why_dark: "Night, or dark outside.",
    shading_why_no_sun: "No sun on the windows.",
    shading_why_cloudy: "Too little sun.",
    shading_why_sun_too_warm: "The sun shines, the room is warm enough.",
    shading_why_sun_heats: "The sun brings more than the window loses.",
    shading_why_loss_exceeds_gain: "The window loses more than the sun brings.",
    settings_title: "Settings · {name}",
    settings_hint: "Empty fields show the default, <i>dashed and in italics</i>. A value of this room has a <b>blue frame</b>, × goes back to the default.",
    set_schedule: "Schedule",
    set_schedule_hint: "The schedule has its own button to save.",
    set_manual: "Manual changes last",
    set_manual_hint: "What happens first ends the change.",
    set_hours_on: "Limited in time",
    f_hours: "At most",
    set_point: "Until the next change in the schedule",
    set_leave: "Until the next absence",
    set_limits: "Heating type and limits",
    set_type_managed: "Kept in Room Properties: {type}",
    f_min_temperature: "Minimum temperature",
    f_max_temperature: "Maximum temperature",
    set_offset: "Offset",
    offset_now: "In the thermostat",
    offset_next: "Suggestion now",
    set_absence: "Presence and setback",
    f_work_delta: "At work or school",
    f_away_delta: "When everybody is away",
    f_far_temperature: "Fixed when far away",
    f_vacation_temperature: "Fixed during a vacation",
    f_away_delay: "Lower only after",
    f_window_temperature: "With an open window",
    set_guests: "Guests count as present",
    set_guests_hint: "from the guest calendar",
    set_holiday: "On public holidays",
    holiday_as_sunday: "like Sunday",
    holiday_as_saturday: "like Saturday",
    holiday_as_ignore: "ignore",
    set_comfort: "Raise and comfort",
    f_surplus_delta: "Raise by the energy management",
    f_surplus_max: "In steps of 1 K up to",
    f_humidity_limit: "Too damp from",
    f_humidity_floor: "Then at least",
    set_switches: "Switches",
    sw_automatic: "Automatic",
    sw_automatic_hint: "off: the integration leaves the room alone",
    at_once: "at once",
    fixed: "fixed",
    minutes_unit: "min",
    to_default: "{name}: back to the default",
    save_settings: "Save",
    saved_wrong: "The maximum is below the minimum.",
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
    choose_area: "Bitte in den Karteneinstellungen einen Bereich auswählen.",
    no_room: "In diesem Bereich ist kein Raum eingerichtet.",
    conf_area: "Bereich",
    conf_compact: "Kompakt: halbe Höhe, ohne Bogen",
    reason_plan: "Plan {plan}",
    reason_plan_holiday_sunday: "{holiday}, Plan wie Sonntag",
    reason_plan_holiday_saturday: "{holiday}, Plan wie Samstag",
    holiday_holiday: "Feiertag",
    holiday_christmas_eve: "Heiligabend",
    holiday_new_years_eve: "Silvester",
    reason_manual: "Plan {plan} · am Gerät manuell {device}",
    reason_off: "Am Gerät ausgeschaltet",
    reason_plan_missing: "Kein Wochenprogramm lesbar",
    reason_no_data: "Gruppe meldet keine Werte",
    tag_plan: "Plan",
    tag_plan_holiday_sunday: "Feiertag",
    tag_plan_holiday_saturday: "Feiertag",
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
    next_holiday: "Nächster Feiertag",
    today_holiday: "Heute Feiertag",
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
    reason_override_warmer: "Wärmer {value} bis {until}",
    reason_override_colder: "Kälter {value} bis {until}",
    reason_override_hold: "Gehalten {value}, ohne Plan",
    reason_presence_manual: "Plan {plan} · abwesend gestellt {value}",
    tag_override_warmer: "wärmer",
    tag_override_colder: "kälter",
    tag_override_hold: "gehalten",
    tag_presence_manual: "abwesend",
    mode_auto: "Automatik",
    mode_heat: "Heizen",
    mode_cool: "Kühlen",
    mode_off: "Aus",
    mode_manual: "Manuell",
    mode_warmer: "Wärmer",
    mode_colder: "Kälter",
    mode_absent: "Abwesend",
    mode_party: "Party",
    mode_vacation: "Urlaub",
    mode_title: "Modus · {name}",
    mode_choose: "Modus: {mode}. Anderen wählen",
    mode_group_stay: "Bleibt, bis du es änderst",
    mode_group_back: "Geht von selbst zurück",
    mode_auto_hint: "Folgt dem Plan, der Anwesenheit und dem EMS",
    mode_heat_hint: "Hält das Soll fest, ohne Plan",
    mode_heat_no: "Gerade nicht möglich, die Anlage kühlt",
    mode_cool_hint: "Hält das Soll fest, ohne Plan",
    mode_cool_no: "Gerade nicht möglich, der Raum kühlt nicht",
    mode_off_hint: "Das Thermostat ist ausgeschaltet",
    mode_warmer_hint: "+2 K für 3 Stunden, höchstens bis zum nächsten Planwechsel",
    mode_colder_hint: "−2 K für 3 Stunden, höchstens bis zum nächsten Planwechsel",
    mode_absent_hint: "Sofort, bis jemand aus diesem Raum kommt oder geht",
    mode_absent_open: "Sofort, bis du es beendest. Der Raum hat keine Personen",
    mode_party_hint: "Temperatur und Dauer wählen",
    mode_vacation_hint: "Von und bis wählen",
    mode_vacation_plan: "Geplant von {from} bis {until}",
    mode_vacation_runs: "Bis {until}",
    mode_vacation_switch: "Durch Schalter oder Kalender eingeschaltet",
    left: "noch {t} h",
    until_at: "bis {t}",
    ends_presence: "bis jemand kommt/geht",
    ends_absence: "bis alle weg sind",
    ends_open: "bis auf Widerruf",
    plan_line: "Plan {plan}°",
    plan_line_next: "Plan {plan}° · ab {t} {next}°",
    plan_would: "Plan wäre {plan}°",
    release_plan: "Loslassen: wieder nach Plan",
    go_back: "Zurück zu dem, was vorher galt",
    target_drag: "Soll verschieben",
    off_short: "Aus",
    only_shown: "nur Anzeige",
    party_title: "Party · {name}",
    duration: "Dauer",
    hours_short: "{n} h",
    party_ends: "Endet um {t} Uhr, danach gilt wieder die Automatik.",
    vacation_title: "Urlaub · {name}",
    from_label: "Von",
    until_label: "Bis",
    date: "Datum",
    time: "Uhrzeit",
    applies_to: "Gilt für",
    whole_house: "Ganzes Haus",
    only_room: "Nur {name}",
    vacation_note: "In dieser Zeit gilt die Urlaubstemperatur von {t}.",
    vacation_end: "Urlaub löschen",
    vacation_wrong: "Das Ende muss nach dem Beginn und in der Zukunft liegen.",
    apply: "Übernehmen",
    details_title: "Details · {name}",
    felt: "Gefühlt",
    absolute_short: "Absolut",
    why_title: "Warum {t}?",
    log_title: "Letzte Änderungen von Hand",
    log_none: "Bisher hat niemand etwas von Hand verstellt.",
    log_automation: "Automation",
    log_user: "Home Assistant",
    today: "Heute",
    yesterday: "Gestern",
    shading_title: "Rollo-Empfehlung",
    shading_do_open: "Auf lassen.",
    shading_do_closed: "Schließen.",
    shading_do_shade: "Schattieren.",
    shading_why_dark: "Es ist Nacht oder dunkel.",
    shading_why_no_sun: "Keine Sonne auf den Fenstern.",
    shading_why_cloudy: "Zu wenig Sonne.",
    shading_why_sun_too_warm: "Die Sonne scheint, der Raum ist warm genug.",
    shading_why_sun_heats: "Die Sonne bringt mehr, als das Fenster verliert.",
    shading_why_loss_exceeds_gain: "Das Fenster verliert mehr, als die Sonne bringt.",
    settings_title: "Einstellungen · {name}",
    settings_hint: "Leere Felder zeigen <i>gestrichelt und kursiv</i> die Vorgabe. <b>Blau umrandet</b> ist ein eigener Wert für diesen Raum, das × setzt ihn zurück.",
    set_schedule: "Zeitplan",
    set_schedule_hint: "Der Zeitplan hat seinen eigenen Knopf zum Speichern.",
    set_manual: "Manuelle Änderungen gelten",
    set_manual_hint: "Was zuerst eintritt, beendet die Änderung.",
    set_hours_on: "Zeitlich begrenzt",
    f_hours: "Höchstens",
    set_point: "Bis zum nächsten Planwechsel",
    set_leave: "Bis zur nächsten Abwesenheit",
    set_limits: "Heizart und Grenzwerte",
    set_type_managed: "Kommt aus den Raumeigenschaften: {type}",
    f_min_temperature: "Mindesttemperatur",
    f_max_temperature: "Höchsttemperatur",
    set_offset: "Offset",
    offset_now: "Im Thermostat",
    offset_next: "Vorschlag jetzt",
    set_absence: "Anwesenheit und Absenkung",
    f_work_delta: "Bei Arbeit oder Schule",
    f_away_delta: "Wenn alle weg sind",
    f_far_temperature: "Fest bei „weiter weg“",
    f_vacation_temperature: "Fest im Urlaub",
    f_away_delay: "Erst absenken nach",
    f_window_temperature: "Bei offenem Fenster",
    set_guests: "Gäste zählen als anwesend",
    set_guests_hint: "aus dem Gästekalender",
    set_holiday: "An Feiertagen",
    holiday_as_sunday: "wie Sonntag",
    holiday_as_saturday: "wie Samstag",
    holiday_as_ignore: "ignorieren",
    set_comfort: "Anhebung und Komfort",
    f_surplus_delta: "Anhebung durch das EMS",
    f_surplus_max: "In 1-K-Stufen bis",
    f_humidity_limit: "Zu feucht ab",
    f_humidity_floor: "Dann mindestens",
    set_switches: "Schalter",
    sw_automatic: "Automatik",
    sw_automatic_hint: "aus: die Integration lässt den Raum in Ruhe",
    at_once: "sofort",
    fixed: "fest",
    minutes_unit: "min",
    to_default: "{name}: zurück auf die Vorgabe",
    save_settings: "Speichern",
    saved_wrong: "Der Höchstwert liegt unter dem Mindestwert.",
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
/* Room cards */
.tile { position: relative; gap: 0; cursor: pointer; container-type: inline-size; --track: color-mix(in srgb, var(--primary-text-color) 18%, transparent); }
.tile { --mode: var(--primary-text-color); } .tile.edge-man { --mode: var(--man); } .tile.edge-down { --mode: var(--down); } .tile.edge-up { --mode: var(--up); }
.tile.edge-win { --mode: var(--win); } .tile.edge-bad { --mode: var(--bad); }
.tile { border-width: 2px; padding: 4px 10px 14px; } .tile.low { min-height: 107px; padding: 2px 10px 8px; }
.tile button { flex: none; } .tile svg { flex: none; }
.bar { display: flex; align-items: center; min-height: 44px; } .tile .bar { min-height: 30px; }
.bar > b { flex: 1; min-width: 0; font-size: 18px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .tile .bar > b { font-size: 14px; } .tile .bar .code { font-size: 11px; }
.bar .code { font-weight: 400; } .bar .icon:last-child { margin-right: -10px; } .tile .bar .icon:last-child { margin-right: -7px; }
.icon { flex: none; width: 44px; height: 44px; padding: 0; border: 0; background: none; color: var(--muted); display: flex; align-items: center; justify-content: center; border-radius: 50%; }
.tile .icon { width: 30px; height: 30px; } .tile .icon svg { width: 16px; height: 16px; } .tile .modeb svg { width: 19px; height: 19px; }
.modeb { color: var(--mode); }
/* Small on the screen, but still easy to hit with a finger. */
.tile .icon, .tile .round, .tile .back-to, .mode button { position: relative; } .tile .icon::after, .tile .round::after, .tile .back-to::after, .mode button::after { content: ""; position: absolute; inset: -6px -3px; }
/* The dial is drawn at 348 px and shown at two thirds, so its texts are larger here. */
.dialbox { height: 166px; display: flex; justify-content: center; }
.dial { position: relative; flex: none; width: 348px; height: 252px; transform-origin: top center; transform: scale(.66); }
.dial > svg { position: absolute; inset: 0; } .dial text { font-size: 15px; fill: var(--muted); }
.dial > div { position: absolute; left: 0; right: 0; display: flex; align-items: center; justify-content: center; text-align: center; }
.dial .is { top: 53px; } .is button { display: flex; align-items: baseline; gap: 5px; min-height: 32px; font-size: 17px; color: var(--muted); } .is b { font-size: 21px; font-weight: 600; color: var(--primary-text-color); }
.dial .mode { top: 79px; } .mode button { min-height: 44px; padding: 0 10px; border: 0; background: none; display: flex; align-items: center; gap: 7px; font-size: 20px; font-weight: 600; color: var(--mode); }
.dial .set { top: 121px; gap: 1px; } .set b { width: 122px; font-size: 58px; line-height: 64px; font-weight: 500; letter-spacing: -2px; text-align: center; white-space: nowrap; }
.dial .round { width: 50px; height: 50px; font-size: 27px; }
.dial .plan { top: 186px; } .plan span { max-width: 224px; font-size: 17px; line-height: 21px; color: var(--muted); display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; } .plan.one span { -webkit-line-clamp: 1; }
.dial .lasts { top: 207px; font-size: 15px; } .dial .back-to { width: 38px; } .lasts { font-weight: 600; color: var(--mode); }
.plain em { font-style: normal; }
.back-to { width: 44px; height: 44px; padding: 0; border: 0; background: none; color: inherit; display: flex; align-items: center; justify-content: center; border-radius: 50%; }
.handle { position: absolute; width: 64px; height: 64px; padding: 0; border: 0; border-radius: 50%; background: transparent; touch-action: none; cursor: grab; }
.handle.held { cursor: grabbing; background: color-mix(in srgb, var(--primary-text-color) 16%, transparent); }
.foot { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-top: 6px; font-size: 12px; color: var(--muted); }
.foot > span { display: flex; align-items: center; gap: 4px; } .foot b { font-weight: 600; color: var(--primary-text-color); } .foot .doing { font-size: inherit; } .foot .note { font-size: 11px; text-align: center; } .foot svg { width: 14px; height: 14px; }
.tile .vbar { position: absolute; left: 0; right: 0; bottom: 0; height: 4px; margin: 0; }
.foot .doing, .foot .lasts { white-space: nowrap; }
.tile .failed { padding: 0; margin-top: 6px; font-size: 12px; }
.round { width: 44px; height: 44px; border-radius: 50%; border: 1px solid var(--divider-color); background: var(--soft); font-size: 22px; line-height: 1; text-align: center; padding: 0; }
.tile .round { border-color: color-mix(in srgb, var(--primary-text-color) 32%, transparent); background: color-mix(in srgb, var(--primary-text-color) 5%, transparent); }
.low .mid { display: flex; align-items: center; gap: 6px; } .low .meas { flex: 1; min-width: 0; font-size: 12px; line-height: 17px; color: var(--muted); }
.meas button { display: block; } .meas b { font-size: 14px; font-weight: 600; color: var(--primary-text-color); white-space: nowrap; } .meas > span { white-space: nowrap; display: flex; align-items: center; gap: 3px; color: var(--primary-text-color); } .meas svg { width: 12px; height: 12px; }
.low .set { display: flex; align-items: center; gap: 4px; } .low .set b { width: 72px; font-size: 31px; line-height: 36px; letter-spacing: -1px; } .low .round { width: 31px; height: 31px; font-size: 17px; }
.low .foot { margin: 0; min-height: 28px; } .low .foot > .lasts, .low .foot > .plan { flex: 1; min-width: 0; } .low .plan span { font-size: 11px; line-height: 13px; max-width: none; text-align: left; } .low .foot .doing { flex: none; }
.low .back-to { width: 28px; height: 28px; } .low .back-to svg { width: 22px; height: 22px; }
/* The outer 14 px on both sides of the dial are empty and may be cut off. */
@container (max-width: 211px) { .dialbox { height: 151px; } .dial { transform: scale(.6); } .low .set { gap: 1px; } .low .set b { width: 62px; font-size: 27px; } .meas em, .meas svg, .foot .doing span, .low .lasts + .doing { display: none; } }
@container (max-width: 191px) { .dialbox { height: 131px; } .dial { transform: scale(.52); } .low .set b { width: 50px; font-size: 22px; } .low .round { width: 28px; height: 28px; }
  .low .foot { gap: 5px; } }
@container (max-width: 165px) { .dialbox { height: 106px; } .dial { transform: scale(.42); } }
/* Popups */
.pop { display: flex; flex-direction: column; gap: 12px; padding: 12px 20px 20px; font-size: 15px; }
.pop .bar b { white-space: normal; } .pop h3 { margin: 0; } .pop p { font-size: 14px; }
.pop .row { min-height: 34px; } .pop .row + .row { border-top: 1px solid var(--divider-color); }
.pop .panel { background: none; }
.group { display: flex; flex-direction: column; gap: 2px; margin: 0 -10px; } .group p { margin: 4px 10px; font-size: 13px; }
.choice { display: flex; align-items: center; gap: 14px; width: 100%; min-height: 54px; padding: 6px 10px; border: 0; border-radius: 10px; background: none; }
.choice b { display: block; font-size: 16px; font-weight: 600; } .choice small { display: block; font-size: 13px; line-height: 1.35; color: var(--muted); } .choice svg { flex: none; }
.choice[aria-checked="true"] { background: color-mix(in srgb, var(--primary-color) 18%, transparent); } .choice:disabled { opacity: .6; cursor: default; }
.choice:not(:disabled):hover { background: color-mix(in srgb, var(--primary-color) 12%, transparent); }
.stepper { display: flex; align-items: center; justify-content: center; gap: 14px; } .stepper b { width: 150px; text-align: center; font-size: 48px; font-weight: 500; }
.picks { display: flex; flex-wrap: wrap; gap: 8px; } .picks button { min-height: 44px; padding: 0 14px; border: 0; border-radius: 10px; background: var(--soft); font-size: 14px; font-weight: 600; }
.picks button[aria-pressed="true"] { background: color-mix(in srgb, var(--primary-color) 26%, transparent); } .picks button:disabled { opacity: .6; cursor: default; }
.when { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 10px; } .when .field { width: 100%; min-width: 0; min-height: 46px; font-size: 16px; }
.ends { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 10px; } .ends .left { margin-right: auto; } .go:disabled { opacity: .5; cursor: default; }
.quiet { border: 0; background: var(--soft); border-radius: 10px; padding: 8px 16px; min-height: 44px; font-weight: 600; }
.three { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; } .three > div { background: var(--soft); border-radius: 10px; padding: 10px 12px; }
.three small { display: block; font-size: 13px; color: var(--muted); } .three b { font-size: 21px; font-weight: 600; white-space: nowrap; } .three i { font-style: normal; font-size: 13px; }
.sets { display: flex; flex-wrap: wrap; align-items: flex-start; gap: 12px; } .sets > div { flex: 1 1 340px; min-width: 0; display: flex; flex-direction: column; gap: 12px; }
.pop .sets .panel, .pop section.panel { background: color-mix(in srgb, var(--soft) 45%, transparent); padding: 14px 16px; gap: 6px; }
.pop .sets details.panel { padding: 0; } .pop summary { padding: 0 16px; } .pop details > .body { padding: 4px 16px 14px; }
.fld { display: flex; align-items: center; gap: 10px; min-height: 50px; font-size: 14px; } .fld > span { flex: 1; min-width: 0; }
.fld > div { flex: none; display: flex; align-items: center; width: 148px; height: 42px; padding-left: 10px; border: 1px dashed var(--muted); border-radius: 10px; }
.fld input { flex: 1; width: 100%; min-width: 0; padding: 0; border: 0; background: none; color: inherit; font: inherit; font-size: 16px; font-weight: 600; appearance: textfield; -moz-appearance: textfield; outline: none; }
.fld input::-webkit-inner-spin-button, .fld input::-webkit-outer-spin-button { appearance: none; margin: 0; }
.fld input::placeholder { color: var(--muted); font-style: italic; font-weight: 400; opacity: 1; }
.fld i { font-style: normal; font-size: 13px; color: var(--muted); padding-right: 10px; } .fld button { display: none; width: 34px; height: 40px; border: 0; background: none; padding: 0; text-align: center; color: var(--primary-color); font-size: 18px; }
.fld.own > div { border: 1.5px solid var(--primary-color); background: color-mix(in srgb, var(--primary-color) 14%, transparent); } .fld.own button { display: block; } .fld > div:focus-within { outline: 2px solid var(--primary-color); outline-offset: 2px; }
.legend i { border: 1px dashed var(--muted); border-radius: 6px; padding: 0 5px; } .legend b { border: 1.5px solid var(--primary-color); border-radius: 6px; padding: 0 5px; font-weight: 600; }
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
dialog.narrow { width: min(440px, calc(100vw - 24px)); } dialog.wide { width: min(900px, calc(100vw - 24px)); }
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

/* One path each, 24 x 24 */
const ICONS = {
  auto: "M12 7v5l3 2M21 12a9 9 0 1 1-18 0a9 9 0 0 1 18 0",
  heat: "M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-2 1-3.5 2-4.5c.5 1.5 1 2 2 2.5c0-3 .5-6 2-9z",
  cool: "M12 3v18M4.2 7.5l15.6 9M19.8 7.5l-15.6 9M9.5 4.5L12 7l2.5-2.5M9.5 19.5L12 17l2.5 2.5",
  off: "M12 3v9M6.3 7a8 8 0 1 0 11.4 0",
  party: "M5 4h14l-7 9zM12 13v7M8 20h8",
  vacation: "M4 8h16v11H4zM9 8V5h6v3M4 13h16",
  absent: "M14 4H6v16h8M10 12h10M17 9l3 3-3 3",
  warmer: "M12 19V5M6 11l6-6 6 6",
  colder: "M12 5v14M6 13l6 6 6-6",
  manual: "M9 11V5.5a1.5 1.5 0 0 1 3 0V11m0-1a1.5 1.5 0 0 1 3 0v1.5a1.5 1.5 0 0 1 3 0V15a6 6 0 0 1-6 6c-3 0-4-1.5-7-6.5c1-1.5 2.5-1 4 .5V11",
  details: "M6 4h12l3 5-9 11L3 9zM3 9h18M9 9l3 11 3-11M6 4l3 5 3-5 3 5 3-5",
  back: "M9 14L4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3",
  drop: "M12 3.5c3 4 5.5 6.5 5.5 10a5.5 5.5 0 0 1-11 0c0-3.5 2.5-6 5.5-10z",
  down: "M7 10l5 5 5-5",
};
const icon = (name, size = 22) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICONS[name]}"/></svg>`;

/* The dial: 240 degrees with 12 K, so 20 degrees for each kelvin. */
const DIAL = { width: 348, height: 252, x: 174, y: 160, start: 150, sweep: 240, span: 12, ring: 138 };
const dialAngle = (low, t) => ((DIAL.start + (DIAL.sweep * clamp(t - low, 0, DIAL.span)) / DIAL.span) * Math.PI) / 180;
const dialPoint = (angle, r) => `${(DIAL.x + r * Math.cos(angle)).toFixed(1)} ${(DIAL.y + r * Math.sin(angle)).toFixed(1)}`;
const dialArc = (a, b) =>
  b - a < 0.002 ? "" : `M${dialPoint(a, DIAL.ring)}A${DIAL.ring} ${DIAL.ring} 0 ${b - a > Math.PI ? 1 : 0} 1 ${dialPoint(b, DIAL.ring)}`;
const dialLine = (angle, from, to) => `M${dialPoint(angle, from)}L${dialPoint(angle, to)}`;
const dialPointer = (angle) => `M${dialPoint(angle, 145)}L${dialPoint(angle - 0.065, 160)}L${dialPoint(angle + 0.065, 160)}Z`;
const dialHandle = (angle) =>
  `left:${(DIAL.x + 152 * Math.cos(angle) - 32).toFixed(1)}px;top:${(DIAL.y + 152 * Math.sin(angle) - 32).toFixed(1)}px`;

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
    this._popup = document.createElement("dialog");
    this.shadowRoot.append(this._root, this._dialog, this._popup);
    this._histListen();
    this._popListen();
    this._dragListen();
    this._room = null;
    this._pop = null;
    this._drag = null;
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
        // Not when a tap just misses − or +, and not at the end of a drag.
        const other = event.target.closest(".set, button:not([data-hist])");
        if (card && !other) this._histOpen(card.dataset.hist);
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
      if (target.dataset.field) this._fieldInput(target);
      if (target.dataset.when) this._pop.draft[target.dataset.when] = target.value;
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

  _send(message, done, type = "room") {
    return this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/${type}`, ...message }).then(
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

  /* Buttons of the room cards, the popups and the week program editor. */
  _own(element) {
    const button = element.closest("[data-open],[data-reset],[data-pop],[data-step],[data-sched]");
    if (!button) return false;
    const { open, reset, pop, step, sched, roomId } = button.dataset;
    if (open !== undefined) {
      this._popOpen(open, roomId, button.dataset.key);
    } else if (reset !== undefined) {
      this._mode(roomId, "reset");
    } else if (pop !== undefined) {
      this._popAct(pop, button);
    } else if (step !== undefined) {
      this._nudge(roomId, Number(step));
    } else if (sched !== undefined) {
      this._schedAct(sched, button);
    }
    return true;
  }

  /* − and + of the room cards: sent once the tapping stops. */
  _nudge(roomId, delta) {
    const room = this._data?.rooms[roomId];
    if (!room) return;
    const base = this._pending[roomId] ?? (room.hvac_mode === "off" ? room.automatic_target : room.target) ?? room.plan ?? 20;
    this._pending[roomId] = this._within(room, base + delta);
    this._render();
    clearTimeout(this._timers[roomId]);
    this._timers[roomId] = setTimeout(() => this._sendTarget(roomId), 1500);
  }

  /* On the grid and in the limits of the room, as the thermostat takes it. */
  _within(room, value) {
    return clamp(half(value), Math.max(room.limits.min ?? 5, 5), Math.min(room.limits.max ?? 30, 30));
  }

  /* Another target. That of the automatic ends the manual change. */
  _sendTarget(roomId) {
    const target = this._pending[roomId];
    this._send(
      { room_id: roomId, target },
      () => {
        if (this._pending[roomId] === target) delete this._pending[roomId];
      },
      "mode"
    );
  }

  _mode(roomId, mode, more = {}) {
    clearTimeout(this._timers[roomId]);
    delete this._pending[roomId];
    this._send({ room_id: roomId, mode, ...more }, undefined, "mode");
  }

  /* --- The triangle on the dial ------------------------------------------- */

  _dragListen() {
    const root = this._root;
    root.addEventListener("pointerdown", (event) => {
      const handle = event.target.closest(".handle");
      const room = handle && this._data?.rooms[handle.dataset.roomId];
      if (!room || event.button) return;
      handle.setPointerCapture(event.pointerId);
      handle.classList.add("held");
      clearTimeout(this._timers[room.id]);
      this._drag = { room, handle, moved: false, value: this._pending[room.id] ?? room.target };
    });
    root.addEventListener("pointermove", (event) => {
      const drag = this._drag;
      if (!drag) return;
      const dial = drag.handle.closest(".dial");
      const box = dial.getBoundingClientRect();
      const scale = DIAL.width / box.width;
      const x = (event.clientX - box.left) * scale - DIAL.x;
      const y = (event.clientY - box.top) * scale - DIAL.y;
      const way = ((Math.atan2(y, x) * 180) / Math.PI - DIAL.start + 720) % 360;
      // Below the open end of the dial: the nearer end
      const share = way > 300 ? 0 : Math.min(way / DIAL.sweep, 1);
      const value = this._within(drag.room, this._scale(drag.room) + share * DIAL.span);
      if (value === drag.value) return;
      drag.value = value;
      drag.moved = true;
      this._dragShow(dial);
    });
    const end = (event) => {
      const drag = this._drag;
      if (!drag) return;
      this._drag = null;
      this._html = null;
      const roomId = drag.room.id;
      if (event.type === "pointerup" && drag.moved) {
        this._pending[roomId] = drag.value;
        this._sendTarget(roomId);
      } else if (this._pending[roomId] !== undefined) this._sendTarget(roomId);
      // After the click that follows, or its button would be gone.
      setTimeout(() => this._render());
    };
    for (const name of ["pointerup", "pointercancel"]) root.addEventListener(name, end);
    root.addEventListener("keydown", (event) => {
      const handle = event.target.closest(".handle");
      const step = { ArrowUp: 0.5, ArrowRight: 0.5, ArrowDown: -0.5, ArrowLeft: -0.5 }[event.key];
      if (!handle || !step) return;
      event.preventDefault();
      this._nudge(handle.dataset.roomId, step);
    });
  }

  /* Moves the parts of the dial, without drawing the card again. */
  _dragShow(dial) {
    const { room, handle, value } = this._drag;
    const angle = dialAngle(this._scale(room), value);
    handle.style.cssText = dialHandle(angle);
    const pointer = dial.querySelector(".pointer");
    pointer.setAttribute("d", dialPointer(angle));
    dial.querySelector(".set b").textContent = this._num(value);
    const back = this._isPlan(room, value);
    pointer.style.fill = back ? "var(--primary-text-color)" : "var(--man)";
    const plan = dial.querySelector(".plan");
    plan.classList.remove("one");
    plan.firstElementChild.textContent = back ? this._t("release_plan") : this._planLine(room, "plan_line");
    dial.querySelector(".lasts")?.remove();
  }

  /* Whether this target means: back to the automatic. */
  _isPlan(room, value) {
    if (["heat", "cool"].includes(room.control.mode) || room.automatic_target === null) return false;
    return Math.abs(value - room.automatic_target) < 0.25;
  }

  /* The lowest temperature on the dial */
  _scale(room) {
    return room.mode === "cooling" ? 18 : 15;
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
    // The time that is left
    this._clock = setInterval(() => this._render(), 30000);
    this._subscribe();
    this._render();
  }

  disconnectedCallback() {
    this._dialog.close();
    this._popup.close();
    clearInterval(this._clock);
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

  /* A name from the calendar, or a day the integration knows itself. */
  _holidayName({ name, key }) {
    return name || this._t(`holiday_${key}`);
  }

  _holidayText(room) {
    const { holiday } = room;
    return holiday ? this._t(`reason_plan_holiday_${holiday.like}`, { holiday: this._holidayName(holiday) }) : "";
  }

  _reason(room) {
    if (room.reason.startsWith("plan_holiday")) return this._holidayText(room);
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
    if (this.shadowRoot.activeElement?.matches("input, select") || this._drag) return;
    if (this._pop) this._popDraw();
    let body;
    if (!this._data) {
      body = `<div class="panel"><p>${this._t(this._error ? "error" : "loading")}</p></div>`;
    } else {
      body = this._body();
    }
    const html = `<style>${STYLE}</style><div class="page">${body}</div>`;
    if (html === this._html) return;
    // Keep the keyboard focus over an update.
    const active = this.shadowRoot.activeElement;
    const focused = this._root.contains(active) ? active : null;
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
    if (selector) this._root.querySelector(selector)?.focus({ preventScroll: true });
  }

  get _admin() {
    return Boolean(this._hass?.user?.is_admin);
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
    const holiday = data.holidays?.[0];
    if (data.externals.length || Object.keys(data.calendars || {}).length || holiday) {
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
      if (holiday) {
        const day = new Intl.DateTimeFormat(this._language, {
          weekday: "short", day: "2-digit", month: "2-digit", timeZone: "UTC",
        }).format(new Date(`${holiday.date}T12:00:00Z`));
        list.push(
          `<div class="row"><span>${this._t(holiday.date === data.time.slice(0, 10) ? "today_holiday" : "next_holiday")}</span><span class="text">${escapeHtml(`${day} · ${this._holidayName(holiday)}`)}</span></div>`
        );
      }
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
    else if (this._pending[room.id] !== undefined) edge = this._isPlan(room, this._pending[room.id]) ? "" : "man";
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
    return `<span class="doing"><b>${marks.doing}</b><span>${valve}</span></span>`;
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
      <span class="why">${escapeHtml(this._reason(room))}</span>
      ${this._doing(room, marks)}
      <span class="tags">${tags.join("")}</span>${this._vbar(marks)}</button>`;
  }

  /* --- Room cards -------------------------------------------------------- */

  /* What both room cards show, with the target that is about to be sent. */
  _view(room) {
    const pending = this._pending[room.id];
    const back = pending !== undefined && this._isPlan(room, pending);
    const held = ["heat", "cool"].includes(room.control.mode);
    let control = room.control;
    if (pending !== undefined && !held)
      control = { mode: back ? "auto" : "manual", ends: null, reset: false };
    const off = control.mode === "off";
    const target = pending ?? room.target;
    const no_data = ["no_data", "plan_missing"].includes(room.reason);
    let line;
    if (no_data) line = this._reason(room);
    else if (pending !== undefined) line = this._planLine(room, back ? "plan_line" : "plan_would");
    else if (control.mode === "auto" || control.mode === "absent") line = room.reason === "plan" ? this._planLine(room) : this._reason(room);
    else if (["window", "humidity"].includes(room.reason.split("_")[0])) line = this._reason(room);
    else line = room.plan == null ? "" : this._planLine(room, "plan_would");
    return { control, off, target, line, lasts: this._lasts(control), marks: this._marks(room) };
  }

  _planLine(room, key) {
    const next = room.next_switch;
    return this._t(key ?? (next ? "plan_line_next" : "plan_line"), {
      plan: this._num(room.plan),
      t: next?.at.slice(11, 16),
      next: this._num(next?.temperature),
    });
  }

  /* How long the mode still lasts, in words. */
  _lasts({ mode, ends, until }) {
    if (!ends) return "";
    if (ends !== "time") return this._t(`ends_${ends}`);
    const minutes = Math.max(0, Math.ceil((new Date(until) - Date.now()) / 60000));
    if (mode !== "party" && mode !== "vacation" && minutes < 1440)
      return this._t("left", { t: `${Math.floor(minutes / 60)}:${String(minutes % 60).padStart(2, "0")}` });
    return this._t("until_at", { t: this._moment(until) });
  }

  /* A time of Home Assistant, with the date unless it is within a day. */
  _moment(iso) {
    const near = Math.abs(new Date(iso) - Date.now()) < 24 * HOUR;
    // Wall clock time of Home Assistant
    const at = new Date(`${iso.slice(0, 16)}:00Z`);
    const date = near ? {} : { day: "2-digit", month: "2-digit" };
    const format = (options) => new Intl.DateTimeFormat(this._language, { timeZone: "UTC", ...options }).format(at);
    const time = format({ hour: "2-digit", minute: "2-digit" });
    return near ? time : `${format(date)} ${time}`;
  }

  _backButton(room, { ends, until, start }) {
    const all = new Date(until) - new Date(start);
    const share = ends === "time" && all > 0 ? clamp((new Date(until) - Date.now()) / all, 0, 1) : 1;
    const id = escapeHtml(room.id);
    return `<button class="back-to" data-reset data-room-id="${id}" data-key="reset-${id}" title="${this._t("go_back")}" aria-label="${this._t("go_back")}">
      <svg width="30" height="30" viewBox="0 0 30 30" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="15" cy="15" r="13" opacity=".25"/>
        <circle cx="15" cy="15" r="13" pathLength="100" stroke-dasharray="${(share * 100).toFixed(0)} 100" transform="rotate(-90 15 15)"/>
        <path transform="translate(7 6.5) scale(.68)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" d="${ICONS.back}"/></svg></button>`;
  }

  _opener(room, what, inside, label, css = "icon") {
    const id = escapeHtml(room.id);
    return `<button class="${css}" data-open="${what}" data-room-id="${id}" data-key="${what}-${id}" aria-haspopup="dialog" ${label ? `aria-label="${escapeHtml(label)}"` : ""}>${inside}</button>`;
  }

  _bar(room, mode = "") {
    return `<div class="bar"><b>${escapeHtml(room.name)} <span class="code">${escapeHtml(room.code)}</span></b>${mode}
      ${this._opener(room, "details", icon("details", 20), this._t("details"))}
      ${this._admin ? this._opener(room, "settings", GEAR, this._t("settings")) : ""}</div>`;
  }

  _stepper(room, { off, target }) {
    const id = escapeHtml(room.id);
    const step = (delta, label, sign) =>
      `<button class="round" data-step="${delta}" data-room-id="${id}" data-key="step-${id}-${delta}" aria-label="${this._t(label)}">${sign}</button>`;
    return `<div class="set">${step(-0.5, "lower", "−")}<b>${off ? this._t("off_short") : this._num(target)}</b>${step(0.5, "higher", "+")}</div>`;
  }

  /* The measured value is the button for the history. A tap anywhere else on
     the card does the same. */
  _measured(room) {
    const id = escapeHtml(room.id);
    const value = `${this._num(room.temperature.result)}°`;
    return `<button class="plain" data-hist="${id}" data-key="hist-${id}" aria-haspopup="dialog" aria-label="${this._t("actual")} ${value}, ${this._t("history_open")}"><em>${this._t("actual")}</em> <b>${value}</b></button>`;
  }

  _shell(room, size, marks, body) {
    const note = !room.automatic ? "automatic_off" : room.writing ? "" : "only_shown";
    const failed = this._failed === room.id ? `<p class="failed" role="alert">${this._t("failed")}</p>` : "";
    return `<div class="room tile ${size} ${marks.css}" data-hist="${escapeHtml(room.id)}">${body(
      note ? `<span class="note">${this._t(note)}</span>` : ""
    )}${failed}${this._vbar(marks)}</div>`;
  }

  /* The normal card. Blue up to the measured temperature, orange above it.
     The triangle outside is the target, the dark notch is the schedule. */
  _big(room) {
    const view = this._view(room);
    const { control, marks, off, target } = view;
    const id = escapeHtml(room.id);
    const low = this._scale(room);
    const angle = (t) => dialAngle(low, t);
    const start = angle(low);
    const end = angle(low + DIAL.span);
    const actual = room.temperature.result;
    const path = (d, stroke, width, more = "") =>
      d ? `<path d="${d}" style="stroke:${stroke}" stroke-width="${width}" stroke-linecap="round" ${more}/>` : "";
    let scale = "";
    for (let t = low; t <= low + DIAL.span; t++) scale += dialLine(angle(t), 121, (t - low) % 3 ? 125 : 129);
    const labels = [3, 6, 9].map((k) => {
      const [x, y] = dialPoint(angle(low + k), k === 6 ? 114 : 103).split(" ");
      return `<text x="${x}" y="${Number(y) + 4}" text-anchor="middle">${low + k}</text>`;
    });
    const hasTarget = !off && target != null && actual != null;
    const at = hasTarget ? angle(target) : 0;
    const handle = hasTarget
      ? `<button class="handle" role="slider" data-room-id="${id}" data-key="dial-${id}" style="${dialHandle(at)}" aria-label="${this._t("target_drag")}"
          aria-valuemin="${Math.max(room.limits.min ?? 5, 5)}" aria-valuemax="${Math.min(room.limits.max ?? 30, 30)}" aria-valuenow="${target}" aria-valuetext="${this._deg(target)}"></button>`
      : "";
    const lasts = view.lasts
      ? `<div class="lasts"><span>${view.lasts}</span>${control.reset ? this._backButton(room, control) : ""}</div>`
      : "";
    const mode = this._t(`mode_${control.mode}`);
    return this._shell(room, "big", marks, (note) => `${this._bar(room)}
      <div class="dialbox"><div class="dial">
        <svg width="${DIAL.width}" height="${DIAL.height}" viewBox="0 0 ${DIAL.width} ${DIAL.height}" fill="none" aria-hidden="true">
          <defs><linearGradient id="cold" gradientUnits="userSpaceOnUse" x1="40" y1="220" x2="180" y2="20"><stop offset="0" stop-color="#1c6fc0"/><stop offset="1" stop-color="#8ed0ff"/></linearGradient>
          <linearGradient id="warm" gradientUnits="userSpaceOnUse" x1="150" y1="20" x2="310" y2="220"><stop offset="0" stop-color="#ffc58a"/><stop offset="1" stop-color="#ee8208"/></linearGradient></defs>
          ${path(dialArc(start, end), "var(--track)", 13)}
          ${actual == null ? "" : path(dialArc(start, angle(actual)), "url(#cold)", 13) + path(dialArc(angle(actual), end), "url(#warm)", 13)}
          ${path(scale, "var(--muted)", 1.5, 'opacity=".6"')}
          ${room.plan == null || actual == null ? "" : path(dialLine(angle(room.plan), 131, 145), "var(--card-background-color, #111)", 3)}
          ${actual == null ? "" : path(dialLine(angle(actual), 129, 147), "var(--primary-text-color)", 5)}
          ${hasTarget ? `<path class="pointer" d="${dialPointer(at)}" style="fill:var(--mode);stroke:var(--card-background-color, #111)" stroke-width="2" stroke-linejoin="round"/>` : ""}
          ${labels.join("")}</svg>
        <div class="is">${this._measured(room)}</div>
        <div class="mode">${this._opener(room, "mode", `${icon(control.mode, 20)}${mode}${icon("down", 16)}`, this._t("mode_choose", { mode }), "")}</div>
        ${this._stepper(room, view)}
        <div class="plan ${lasts ? "one" : ""}"><span>${escapeHtml(view.line)}</span></div>${lasts}${handle}
      </div></div>
      <div class="foot"><span>${icon("drop", 17)}<b>${this._num(room.humidity.result, "%", 0)}</b></span>${note}${this._doing(room, marks)}</div>`);
  }

  /* The compact card: half the height, no dial, the mode as a symbol. */
  _low(room) {
    const view = this._view(room);
    const { control, marks } = view;
    const mode = this._opener(room, "mode", icon(control.mode), this._t("mode_choose", { mode: this._t(`mode_${control.mode}`) }), "icon modeb");
    const first = view.lasts
      ? `<span class="lasts"><span>${view.lasts}</span>${control.reset ? this._backButton(room, control) : ""}</span>`
      : `<span class="plan"><span>${escapeHtml(view.line)}</span></span>`;
    return this._shell(room, "low", marks, (note) => `${this._bar(room, mode)}
      <div class="mid"><div class="meas">${this._measured(room)}<span>${icon("drop", 15)}${this._num(room.humidity.result, "%", 0)}</span></div>${this._stepper(room, view)}</div>
      <div class="foot">${first}${note || `<span class="doing"><b>${marks.doing}</b></span>`}</div>`);
  }

  /* --- Popups of the room cards ------------------------------------------ */

  _popListen() {
    const popup = this._popup;
    popup.addEventListener("click", (event) => {
      // The dialog itself is only hit outside of its content.
      if (event.target === popup) popup.close();
    });
    popup.addEventListener("close", () => {
      const key = this._pop?.key;
      this._pop = null;
      this._sched = null;
      this._fill = null;
      popup.innerHTML = "";
      if (key) this._root.querySelector(`[data-key="${CSS.escape(key)}"]`)?.focus({ preventScroll: true });
    });
  }

  _popOpen(kind, roomId, key) {
    const room = this._data?.rooms[roomId];
    if (!room) return;
    this._pop = { kind, roomId, key: key ?? this._pop?.key, draft: this._popDraft(kind, room), html: null };
    if (kind === "settings") this._loadSettings();
    this._popup.className = { settings: "wide", details: "" }[kind] ?? "narrow";
    this._popDraw();
    if (!this._popup.open) this._popup.showModal();
    this._popup.scrollTop = 0;
  }

  _popDraft(kind, room) {
    if (kind === "party") return { temperature: this._within(room, Math.max(room.target ?? 21, 22)), hours: 4 };
    if (kind === "vacation") {
      const { scope, from, until } = room.vacation;
      const planned = scope === "room" || scope === "house";
      const day = this._data.time.slice(0, 10);
      const week = new Date(`${day}T12:00:00Z`);
      week.setUTCDate(week.getUTCDate() + 7);
      return {
        planned: planned ? scope : null,
        from_date: planned ? from.slice(0, 10) : day,
        from_time: planned ? from.slice(11, 16) : "12:00",
        until_date: planned ? until.slice(0, 10) : week.toISOString().slice(0, 10),
        until_time: planned ? until.slice(11, 16) : "12:00",
        house: scope !== "room",
      };
    }
    return { values: {}, switches: {}, raise: undefined, conditions: {} };
  }

  _popDraw() {
    const pop = this._pop;
    const room = this._data?.rooms[pop.roomId];
    if (!room) return this._popup.close();
    const body = {
      mode: () => this._modeMenu(room),
      party: () => this._partyBox(room),
      vacation: () => this._vacationBox(room),
      details: () => this._detailsBox(room),
      settings: () => this._settingsBox(room),
    }[pop.kind]();
    const title = this._t(`${pop.kind}_title`, { name: room.name });
    const html = `<div class="pop"><div class="bar"><b>${escapeHtml(title)}</b><button class="icon" data-pop="close" aria-label="${this._t("history_close")}">${CLOSE}</button></div>${body}
      ${pop.error ? `<p class="failed" role="alert" style="padding:0">${escapeHtml(pop.error)}</p>` : ""}</div>`;
    if (html === pop.html) return;
    const active = this.shadowRoot.activeElement;
    const key = this._popup.contains(active) ? active.dataset.key : null;
    pop.html = html;
    this._popup.setAttribute("aria-label", title);
    this._popup.innerHTML = html;
    if (key) this._popup.querySelector(`[data-key="${CSS.escape(key)}"]`)?.focus({ preventScroll: true });
  }

  _popFail(pop, text) {
    if (this._pop !== pop) return;
    pop.busy = false;
    pop.error = text ?? this._t("failed");
    this._render();
  }

  /* Sends what the popup is for and closes it once that worked. */
  _popSend(type, message) {
    const pop = this._pop;
    if (pop.busy) return;
    pop.busy = true;
    pop.error = null;
    clearTimeout(this._timers[pop.roomId]);
    delete this._pending[pop.roomId];
    this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/${type}`, room_id: pop.roomId, ...message }).then(
      () => {
        this._setFailed(null);
        if (this._pop === pop) this._popup.close();
      },
      (error) => this._popFail(pop, error?.code === "max_below_min" ? this._t("saved_wrong") : null)
    );
  }

  _popAct(what, button) {
    const pop = this._pop;
    if (!pop) return;
    const { draft, roomId } = pop;
    const room = this._data.rooms[roomId];
    const { value } = button.dataset;
    pop.error = null;
    if (what === "close") return this._popup.close();
    if (what === "mode") return this._popSend("mode", { mode: value });
    if (what === "temperature") draft.temperature = this._within(room, draft.temperature + Number(value));
    else if (what === "hours") draft.hours = Number(value);
    else if (what === "party") return this._popSend("mode", { mode: "party", ...draft });
    else if (what === "scope") draft.house = value === "house";
    else if (what === "vacation") {
      const from = `${draft.from_date}T${draft.from_time}`;
      const until = `${draft.until_date}T${draft.until_time}`;
      const now = this._data.time.slice(0, 16);
      if (from.length < 16 || until.length < 16 || until <= from || until <= now) pop.error = this._t("vacation_wrong");
      else return this._saveVacation(pop, { house: draft.house, from, until });
    } else if (what === "vacation-end") return this._popSend("vacation", { house: draft.planned === "house" });
    else if (what === "clear") {
      draft.values[value] = "";
    } else if (what === "switch") {
      draft.switches[value] = button.dataset.on === "true";
    } else if (what === "condition") {
      draft.conditions[value] = button.dataset.on === "true";
    } else if (what === "raise") draft.raise = value;
    else if (what === "value") draft.values[value] = button.dataset.on === undefined ? button.dataset.to : button.dataset.on === "true";
    else if (what === "save") return this._saveSettings();
    this._render();
  }

  /* The vacation of the house becomes one of the room: end the old one first. */
  _saveVacation(pop, plan) {
    if (pop.draft.planned !== "house" || plan.house) return this._popSend("vacation", plan);
    this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/vacation`, room_id: pop.roomId, house: true }).then(
      () => this._pop === pop && this._popSend("vacation", plan),
      () => this._popFail(pop)
    );
  }

  _modeMenu(room) {
    const { mode } = room.control;
    const cooling = room.mode === "cooling";
    const { active, from, until, scope } = room.vacation;
    const vacation = !scope
      ? "mode_vacation_hint"
      : scope === "switch"
        ? "mode_vacation_switch"
        : active
          ? "mode_vacation_runs"
          : "mode_vacation_plan";
    const times = { from: from && this._moment(from), until: until && this._moment(until) };
    const choice = (name, hint, opens = false, disabled = false) =>
      `<button class="choice" role="menuitemradio" aria-checked="${mode === name}" ${disabled ? "disabled" : ""} data-key="choice-${name}"
        ${opens ? `data-open="${name}" data-room-id="${escapeHtml(room.id)}"` : `data-pop="mode" data-value="${name}"`}>${icon(name, 24)}
        <span><b>${this._t(`mode_${name}`)}${opens ? " …" : ""}</b><small>${this._t(hint, times)}</small></span></button>`;
    return `<div class="group" role="menu"><p>${this._t("mode_group_stay")}</p>
        ${choice("auto", "mode_auto_hint")}
        ${choice("heat", cooling ? "mode_heat_no" : "mode_heat_hint", false, cooling)}
        ${choice("cool", room.cooling ? "mode_cool_hint" : "mode_cool_no", false, !room.cooling)}
        ${choice("off", "mode_off_hint")}
        <p>${this._t("mode_group_back")}</p>
        ${choice("warmer", "mode_warmer_hint")}${choice("colder", "mode_colder_hint")}
        ${choice("absent", room.persons.length ? "mode_absent_hint" : "mode_absent_open")}
        ${choice("party", "mode_party_hint", true)}${choice("vacation", vacation, true)}</div>`;
  }

  _picks(name, options, chosen, disabled = false) {
    return `<div class="picks">${options
      .map(
        ([value, text]) =>
          `<button data-pop="${name}" data-value="${escapeHtml(value)}" data-key="pick-${name}-${escapeHtml(value)}" aria-pressed="${String(value) === String(chosen)}" ${disabled ? "disabled" : ""}>${escapeHtml(text)}</button>`
      )
      .join("")}</div>`;
  }

  _popEnds(what, text, more = "", disabled = this._pop.busy) {
    return `<div class="ends">${more}<button class="quiet" data-pop="close">${this._t("cancel")}</button>
      <button class="go" data-pop="${what}" data-key="go" ${disabled ? "disabled" : ""}>${this._t(text)}</button></div>`;
  }

  _partyBox(room) {
    const { temperature, hours } = this._pop.draft;
    const step = (d, label, sign) =>
      `<button class="round" data-pop="temperature" data-value="${d}" data-key="party${d}" aria-label="${this._t(label)}">${sign}</button>`;
    // The wall clock of Home Assistant
    const end = new Date(new Date(`${this._data.time.slice(0, 16)}:00Z`).getTime() + hours * HOUR);
    return `<p>${this._t("temperature")}</p>
      <div class="stepper">${step(-0.5, "lower", "−")}<b>${this._num(temperature)}°</b>${step(0.5, "higher", "+")}</div>
      <p>${this._t("duration")}</p>
      ${this._picks("hours", [2, 3, 4, 6, 8].map((n) => [n, this._t("hours_short", { n })]), hours)}
      <p>${this._t("party_ends", { t: end.toISOString().slice(11, 16) })}</p>
      ${this._popEnds("party", "start")}`;
  }

  _vacationBox(room) {
    const { draft } = this._pop;
    const when = (name) => `<p>${this._t(`${name}_label`)}</p><div class="when">
      <input class="field" type="date" required data-when="${name}_date" data-key="${name}_date" value="${draft[`${name}_date`]}" aria-label="${this._t(`${name}_label`)}, ${this._t("date")}">
      <input class="field" type="time" required data-when="${name}_time" data-key="${name}_time" value="${draft[`${name}_time`]}" aria-label="${this._t(`${name}_label`)}, ${this._t("time")}"></div>`;
    return `${when("from")}${when("until")}
      <p>${this._t("applies_to")}</p>
      ${this._picks("scope", [["house", this._t("whole_house")], ["room", this._t("only_room", { name: room.name })]], draft.house ? "house" : "room")}
      <p>${room.mode === "cooling" ? this._t("reason_vacation_cooling") : this._t("vacation_note", { t: this._deg(room.vacation.temperature) })}</p>
      ${this._popEnds("vacation", "apply", draft.planned ? `<button class="quiet left" data-pop="vacation-end">${this._t("vacation_end")}</button>` : "")}`;
  }

  _logLine(entry) {
    const day = entry.at.slice(0, 10);
    const today = this._data.time.slice(0, 10);
    const before = new Date(`${today}T12:00:00Z`);
    before.setUTCDate(before.getUTCDate() - 1);
    const at = new Date(`${entry.at.slice(0, 16)}:00Z`);
    const format = (options) => new Intl.DateTimeFormat(this._language, { timeZone: "UTC", ...options }).format(at);
    const date =
      day === today
        ? this._t("today")
        : day === before.toISOString().slice(0, 10)
          ? this._t("yesterday")
          : format({ day: "2-digit", month: "2-digit" });
    const names = { manual: "", hold: this._t("tag_override_hold") };
    const what = [names[entry.kind] ?? this._t(`mode_${entry.kind}`), entry.value === null ? "" : this._deg(entry.value)];
    const { type, name } = entry.source;
    const who =
      type === "user" ? [name, this._t("log_user")].filter(Boolean).join(", ") : type === "device" ? name : this._t("log_automation");
    return `<div class="row"><span>${date} ${format({ hour: "2-digit", minute: "2-digit" })} · ${escapeHtml(what.filter(Boolean).join(" "))}</span><span class="text">${escapeHtml(who)}</span></div>`;
  }

  _detailsBox(room) {
    const figure = (label, value, unit) =>
      `<div><small>${this._t(label)}</small><b>${this._num(value)}</b> <i>${unit}</i></div>`;
    const section = (title, body) => (body ? `<section class="body" style="gap:4px"><h3>${title}</h3>${body}</section>` : "");
    const windows = room.windows.map(
      (w) =>
        `<div class="row"><span>${escapeHtml(w.name)}</span><span>${this._t(w.state ? `window_${w.state}` : "unknown")}</span></div>`
    );
    const persons = room.persons.map((p) => this._personPill(p)).join("") +
      (room.guests ? `<div class="row"><span>${this._t("guests_here")}</span><span class="pill up">${this._t("home")}</span></div>` : "") +
      (room.absence ? "" : `<p>${this._t("absence_off")}</p>`);
    const { shading } = room;
    return `<div class="three">${figure("felt", room.felt, "°C")}${figure("dew", room.dew_point?.value, "°C")}${figure("absolute_short", room.dew_point?.absolute_humidity, "g/m³")}</div>
      ${section(room.target == null ? this._t("why_none") : this._t("why_title", { t: this._deg(room.target) }), this._chain(room))}
      ${section(this._t("log_title"), room.log.slice(0, 5).map((entry) => this._logLine(entry)).join("") || `<p>${this._t("log_none")}</p>`)}
      ${section(this._t("persons"), room.persons.length || room.guests ? persons : "")}
      ${section(this._t("windows"), windows.join(""))}
      ${section(this._t("shading_title"), shading ? `<p><b>${this._t(`shading_do_${shading.state}`)}</b> ${this._t(`shading_why_${shading.reason}`)}</p>` : "")}
      ${this._sensors(room)}${this._more(room)}`;
  }

  /* --- Settings of a room, for admins ------------------------------------ */

  _loadSettings() {
    const pop = this._pop;
    this._hass.connection.sendMessagePromise({ type: `${DOMAIN}/settings`, room_id: pop.roomId }).then(
      (settings) => {
        pop.settings = settings;
        if (this._pop === pop) this._render();
      },
      () => this._popFail(pop)
    );
  }

  _fieldInput(input) {
    this._pop.draft.values[input.dataset.field] = input.value;
    input.closest(".fld").classList.toggle("own", input.value !== "" || input.validity.badInput);
    this._popup.querySelector(".go[data-pop=save]").disabled = false;
  }

  /* An empty field shows what applies without an own value. */
  _field(name, unit, field) {
    const { draft } = this._pop;
    const { value, default: standard, min, max, step } = field;
    const digits = step < 1 ? 1 : 0;
    const shown = draft.values[name] ?? value?.toFixed(digits) ?? "";
    let hint = standard == null ? this._t("fixed") : this._num(standard, "", digits);
    if (name === "away_delay" && !standard) hint = this._t("at_once");
    const label = this._t(`f_${name}`);
    return `<label class="fld ${shown === "" ? "" : "own"}"><span>${label}</span><div>
      <input type="number" inputmode="${min < 0 ? "text" : "decimal"}" min="${min}" max="${max}" step="${step}" data-field="${name}" data-key="f-${name}" value="${escapeHtml(shown)}" placeholder="${escapeHtml(hint)}">
      <i>${unit}</i><button data-pop="clear" data-value="${name}" data-key="c-${name}" aria-label="${escapeHtml(this._t("to_default", { name: label }))}">×</button></div></label>`;
  }

  _toggle(what, value, on, text, hint = "") {
    return `<button class="sw" role="switch" aria-checked="${Boolean(on)}" data-pop="${what}" data-value="${value}" data-on="${!on}" data-key="sw-${value}">
      <span>${text}${hint ? `<small>${hint}</small>` : ""}</span><span class="track"></span></button>`;
  }

  _settingsBox(room) {
    const { settings, draft, busy } = this._pop;
    if (!settings) return `<p>${this._t("loading")}</p>`;
    const { fields } = settings;
    const section = (title, body, hint = "") =>
      `<section class="panel"><h3>${this._t(title)}</h3>${hint ? `<p>${this._t(hint)}</p>` : ""}${body}</section>`;
    const field = (name, unit) => this._field(name, unit, fields[name]);
    const own = this._switches(room);
    const toggle = (name) => this._toggle("switch", name, draft.switches[name] ?? own[name], this._t(`sw_${name}`), this._t(`sw_${name}_hint`));
    const condition = (name, text) => this._toggle("condition", name, this._condition(room, name), this._t(text));
    const limited = this._condition(room, "hours_on");
    const hours = room.conditions.hours;
    const type = draft.values.heating_type ?? settings.heating_type;
    const typeName = (name) => this._t(`heating_${name}`);
    const o = room.offset;
    const offset = !room.control_thermostat
      ? ""
      : section(
          "set_offset",
          `${
            o
              ? `<div class="row"><span>${this._t("offset_now")}</span><span>${this._num(o.current, "K")}</span></div>
                 <div class="row"><span>${this._t("offset_next")}</span><span class="${o.current === o.suggested ? "" : "tag up"}">${this._num(o.suggested, "K")}</span></div>
                 ${o.limit_reached ? `<p>${this._t("offset_limit")}</p>` : ""}`
              : `<p>${this._t("offset_wait")}</p>`
          }${toggle("offset_write")}`
        );
    return `<p class="legend">${this._t("settings_hint")}</p>
      <div class="sets"><div>
        <div>${this._week(room)}<p>${this._t("set_schedule_hint")}</p></div>
        ${section(
          "set_manual",
          `${condition("hours_on", "set_hours_on")}${limited ? this._field("hours", this._t("hours_unit"), { value: hours === 3 ? null : hours, default: 3, min: 0.5, max: 72, step: 0.5 }) : ""}
           ${condition("switch_point", "set_point")}${condition("absence", "set_leave")}`,
          "set_manual_hint"
        )}
        ${section(
          "set_limits",
          `${
            settings.heating_type_managed
              ? `<p>${this._t("set_type_managed", { type: typeName(settings.heating_type) })}</p>`
              : `<div class="picks">${settings.heating_types
                  .map((name) => `<button data-pop="value" data-value="heating_type" data-to="${name}" data-key="type-${name}" aria-pressed="${name === type}">${typeName(name)}</button>`)
                  .join("")}</div>`
          }${field("min_temperature", "°C")}${field("max_temperature", "°C")}`
        )}${offset}</div><div>
        ${section(
          "set_absence",
          `${field("work_delta", "K")}${field("away_delta", "K")}${field("far_temperature", "°C")}${field("vacation_temperature", "°C")}
           ${field("away_delay", this._t("minutes_unit"))}${field("window_temperature", "°C")}
           ${this._toggle("value", "guests", draft.values.guests ?? settings.guests, this._t("set_guests"), this._t("set_guests_hint"))}
           <p>${this._t("set_holiday")}</p><div class="picks">${settings.holiday_modes
             .map((name) => `<button data-pop="value" data-value="holiday" data-to="${name}" data-key="holiday-${name}" aria-pressed="${name === (draft.values.holiday ?? settings.holiday)}">${this._t(`holiday_as_${name}`)}</button>`)
             .join("")}</div>`
        )}
        ${section(
          "set_comfort",
          `<p>${this._t("raise_info")}</p>${this._picks("raise", ["off", "always", "day"].map((mode) => [mode, this._t(`raise_${mode}`)]), draft.raise ?? room.raise_mode)}
           ${field("surplus_delta", "K")}${field("surplus_max", "°C")}${field("humidity_limit", "%")}${field("humidity_floor", "°C")}`
        )}
        ${section("set_switches", `${toggle("automatic")}${toggle("write")}${toggle("absence")}${toggle("humidity")}${toggle("cooling")}${room.panels.length ? toggle("panel_sync") : ""}`)}
      </div></div>
      ${this._popEnds("save", busy ? "saving" : "save_settings", "", busy || !Object.keys(this._changedSettings(room)).length)}`;
  }

  _switches(room) {
    return {
      automatic: room.automatic, write: room.write, absence: room.absence, humidity: room.humidity_switch,
      cooling: room.cooling_switch, panel_sync: room.panel_sync, offset_write: room.offset_switch,
    };
  }

  _condition(room, name) {
    return this._pop.draft.conditions[name] ?? (name === "hours_on" ? room.conditions.hours !== null : room.conditions[name]);
  }

  /* Only what differs from what is stored. */
  _changedSettings(room) {
    const { draft, settings } = this._pop;
    const message = {};
    const values = {};
    for (const [name, shown] of Object.entries(draft.values)) {
      if (name === "hours") continue;
      const before = settings.fields[name] ? settings.fields[name].value : settings[name];
      const value = !settings.fields[name] ? shown : shown === "" ? null : Number(shown);
      if (value !== before) values[name] = value;
    }
    if (Object.keys(values).length) message.values = values;
    const now = this._switches(room);
    const switches = Object.entries(draft.switches).filter(([name, on]) => on !== now[name]);
    if (switches.length) message.switches = Object.fromEntries(switches);
    if (draft.raise !== undefined && draft.raise !== room.raise_mode) message.raise = draft.raise;
    const typed = draft.values.hours;
    const conditions = {
      hours: !this._condition(room, "hours_on") ? null : typed === "" ? 3 : Number(typed ?? room.conditions.hours ?? 3),
      switch_point: this._condition(room, "switch_point"),
      absence: this._condition(room, "absence"),
    };
    if (Object.keys(conditions).some((key) => conditions[key] !== room.conditions[key])) message.conditions = conditions;
    return message;
  }

  _saveSettings() {
    const wrong = [...this._popup.querySelectorAll("[data-field]")].find((input) => !input.checkValidity());
    if (wrong) return wrong.reportValidity();
    this._popSend("settings", this._changedSettings(this._data.rooms[this._pop.roomId]));
    this._render();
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

  /* The reason, and the holiday if something else decides. */
  _note(room) {
    const holiday = room.reason.startsWith("plan_holiday") ? "" : this._holidayText(room);
    return escapeHtml([this._reason(room), holiday].filter(Boolean).join(" · "));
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
    let note = this._note(room);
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
      `<label class="check"><input type="checkbox" data-cond="${name}" ${on ? "checked" : ""} ${this._admin ? "" : "disabled"}>${this._t(`cond_${name}`)}${more}</label>`;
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
    const summary = active ? `<b class="man-text">${escapeHtml(this._reason(room))}</b>` : this._t("inactive_now");
    const hoursField = `<input class="field" type="number" required data-cond="hours_value" ${this._admin ? "" : "disabled"} data-draft="${escapeHtml(room.id)}:hours"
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
      <select class="field" data-raise="${escapeHtml(room.id)}" ${this._admin ? "" : "disabled"}>${options.join("")}</select></label></section>`;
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
    const admin = this._admin;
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
    const fill = admin && both && room.p1 ? this._fillBox(room) : "";
    if (!week?.every((d) => d.length))
      return this._fold("schedule", title, "", `${tabs}<p>${this._t(profile === "P4" ? "no_p4" : "no_schedule")}</p>${fill}`, true);
    const shown = week.map((blocks, day) => (ed && ed.day === day ? ed.blocks : blocks));
    const all = shown.flat().map((b) => b[2]);
    const low = Math.min(...all);
    const span = Math.max(...all) - low || 1;
    // The time of Home Assistant, not of the browser
    const [, hh, mm] = /T(\d\d):(\d\d)/.exec(this._data.time);
    // On a holiday another day of the program is running.
    const today = { sunday: 6, saturday: 5 }[room.holiday?.like] ?? this._today();
    const rows = shown.map((blocks, day) => {
      const marker =
        day === today && profile === active ? `<i class="now" style="left:${((+hh * 60 + +mm) / 14.4).toFixed(2)}%"></i>` : "";
      const picked = ed?.day === day ? "picked" : "";
      const attrs = `${admin ? "" : "disabled "}data-sched="day" data-day="${day}" data-p="${profile}" data-room-id="${id}"`;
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
      if (room.holiday) next = `${escapeHtml(this._holidayText(room))}. ${next}`;
      next = `<p>${next}</p>`;
    }
    const editor = ed ? this._editor(room, ed) : admin ? `<p>${this._t("edit_hint")}</p>` : "";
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

/* The card of the room of one area, for the dashboard of that room. */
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
    return this._config?.compact ? 2 : 5;
  }

  getGridOptions() {
    return this._config?.compact ? { columns: 8, min_columns: 5 } : { columns: 8, min_columns: 6 };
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
    return rooms.map((room) => (compact ? this._low(room) : this._big(room))).join("");
  }
}

if (!customElements.get(ROOM_TYPE)) {
  customElements.define(ROOM_TYPE, HmipThermostateRoomCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: ROOM_TYPE,
    name: "HA HMIP Thermostate: Raum / Room",
    description: "One room: dial, mode and settings / Ein Raum: Bogen, Modus und Einstellungen",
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
