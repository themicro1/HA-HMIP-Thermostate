"""Holidays run the program of a Sunday."""

from datetime import date, datetime

import pytest

from custom_components.ha_hmip_thermostate.core import schedule
from custom_components.ha_hmip_thermostate.holidays import event_days
from custom_components.ha_hmip_thermostate.settings import changed_data, room_settings
from homeassistant.core import SupportsResponse

from .conftest import GROUP, PANEL, SCHEDULE, set_climate
from .test_integration import (  # noqa: F401
    auto,
    person,
    room_of,
    set_options,
    tick,
    turn,
)
from .test_stage3 import room_data
from .test_writer import PRESETS, WRITE, calls, data  # noqa: F401


def day(start, end, temperature):
    return {
        "base_temperature": 17.0,
        "periods": [{"starttime": start, "endtime": end, "temperature": temperature}],
    }


# Weekdays 20 degrees from 06:00 to 22:00
PLAN = {
    **SCHEDULE,
    "SATURDAY": day("07:00", "23:00", 20.5),
    "SUNDAY": day("08:00", "23:00", 21.0),
}
CALENDAR = "calendar.feiertage"
CHRISTMAS = [
    # The integration "Holiday" repeats the start as the end.
    {"start": "2026-12-25", "end": "2026-12-25", "summary": "Erster Weihnachtstag"},
    {"start": "2026-12-26", "end": "2026-12-27", "summary": "Zweiter Weihnachtstag"},
]


@pytest.fixture
def events(hass):
    """Answer like the calendars of Home Assistant."""
    found = {CALENDAR: list(CHRISTMAS)}

    async def get_events(call):
        entity_id = call.data["entity_id"]
        return {entity_id: {"events": found[entity_id]}} if entity_id in found else {}

    hass.services.async_register(
        "calendar", "get_events", get_events, supports_response=SupportsResponse.ONLY
    )
    hass.states.async_set(CALENDAR, "off")
    return found


def thermostats(hass, target, state="auto", **attributes):
    for entity_id in (GROUP, PANEL):
        set_climate(
            hass,
            entity_id,
            target,
            state,
            **{**PRESETS, "schedule_data": PLAN, **attributes},
        )


async def at(hass, freezer, when):
    """Go to a UTC time, one hour behind the local one."""
    freezer.move_to(when)
    await tick(hass, freezer, 1)


@pytest.fixture
async def christmas(hass, freezer, calls, auto, events):  # noqa: F811
    """Friday 25 December 05:00 local time, writing is allowed."""
    thermostats(hass, 17.0)
    await at(hass, freezer, "2026-12-25 04:00:00+00:00")
    auto.runtime_data.situation.clear_override(room_of(auto)["id"])
    await set_options(hass, freezer, auto, holiday_calendars=[CALENDAR])
    await tick(hass, freezer, 70)
    for recorded in calls.values():
        recorded.clear()
    return auto


def test_schedule_with_other_weekdays():
    friday = datetime(2026, 12, 25, 7, 0)
    days = {date(2026, 12, 25): 6, date(2026, 12, 26): 6}
    assert schedule.temperature_at(PLAN, friday) == 20.0
    assert schedule.temperature_at(PLAN, friday, days) == 17.0
    point = schedule.next_switch_point(PLAN, friday, days)
    assert (point.at, point.temperature) == (datetime(2026, 12, 25, 8, 0), 21.0)
    # From Thursday evening into the holiday
    evening = datetime(2026, 12, 24, 23, 0)
    point = schedule.next_switch_point(PLAN, evening, days)
    assert point.at == datetime(2026, 12, 25, 8, 0)
    # And out of it again
    point = schedule.next_switch_point(PLAN, datetime(2026, 12, 25, 23, 30), days)
    assert point.at == datetime(2026, 12, 26, 8, 0)


def test_event_days():
    assert event_days(
        [
            *CHRISTMAS,
            {"start": "2026-12-28", "end": "2026-12-30", "summary": "Brückentage"},
            # Appointments are no holidays.
            {
                "start": "2026-12-30T10:00:00+01:00",
                "end": "2026-12-30T11:00:00+01:00",
                "summary": "Zahnarzt",
            },
            {"summary": "broken"},
        ]
    ) == {
        "2026-12-25": "Erster Weihnachtstag",
        "2026-12-26": "Zweiter Weihnachtstag",
        "2026-12-28": "Brückentage",
        "2026-12-29": "Brückentage",
    }


async def test_holiday_like_sunday(hass, freezer, christmas):
    room = room_of(christmas)
    assert room["plan"] == 17.0
    assert room["next_switch"]["at"].startswith("2026-12-25T08:00")
    assert room["next_switch"]["temperature"] == 21.0
    assert room["reason"] == "plan_holiday_sunday"
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Erster Weihnachtstag, Plan wie Sonntag"
    assert [h["date"] for h in christmas.runtime_data.data["holidays"]] == [
        "2026-12-25",
        "2026-12-26",
    ]

    # The Saturday is a holiday as well, the Sunday and the Monday are not.
    await at(hass, freezer, "2026-12-26 06:30:00+00:00")
    assert room_of(christmas)["plan"] == 17.0
    await at(hass, freezer, "2026-12-27 09:00:00+00:00")
    assert room_of(christmas)["plan"] == 21.0
    assert room_of(christmas)["holiday"] is None
    await at(hass, freezer, "2026-12-28 06:30:00+00:00")
    assert room_of(christmas)["plan"] == 20.0


async def test_choice_per_room(hass, freezer, christmas):
    await room_data(hass, christmas, holiday="saturday")
    await at(hass, freezer, "2026-12-25 06:30:00+00:00")
    assert room_of(christmas)["plan"] == 20.5
    assert room_of(christmas)["reason"] == "plan_holiday_saturday"
    await room_data(hass, christmas, holiday="ignore")
    await at(hass, freezer, "2026-12-25 06:35:00+00:00")
    assert room_of(christmas)["plan"] == 20.0
    assert room_of(christmas)["holiday"] is None


async def test_settings_of_the_card(hass, christmas):
    hub = christmas.runtime_data
    room_id = room_of(christmas)["id"]
    settings = room_settings(hub, room_id)
    assert settings["holiday"] == "sunday"
    assert settings["holiday_modes"] == ["sunday", "saturday", "ignore"]
    changed = changed_data(hub.rooms[room_id].data, {"holiday": "ignore"})
    assert changed["holiday"] == "ignore"


async def test_eves(hass, freezer, auto):  # noqa: F811
    thermostats(hass, 17.0)
    await at(hass, freezer, "2026-12-24 04:00:00+00:00")
    auto.runtime_data.situation.clear_override(room_of(auto)["id"])
    await tick(hass, freezer, 61)
    assert room_of(auto)["reason"] == "plan"
    # Works without a calendar.
    await set_options(hass, freezer, auto, holiday_eves=True)
    await tick(hass, freezer, 61)
    assert room_of(auto)["reason"] == "plan_holiday_sunday"
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Heiligabend, Plan wie Sonntag"


async def test_ccu_runs_the_weekday(hass, freezer, calls, christmas):  # noqa: F811
    # 06:00: the CCU heats up like on a Friday, that is no manual change.
    await at(hass, freezer, "2026-12-25 05:00:05+00:00")
    thermostats(hass, 20.0)
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"] is None
    assert room_of(christmas)["target"] == 17.0
    assert data(calls, "set_temperature") == [{"entity_id": GROUP, "temperature": 17.0}]
    thermostats(hass, 17.0)
    await tick(hass, freezer, 70)
    assert room_of(christmas)["override"] is None

    # 08:00: the Sunday program begins.
    await at(hass, freezer, "2026-12-25 07:00:05+00:00")
    await tick(hass, freezer, 6)
    assert data(calls, "set_temperature")[-1]["temperature"] == 21.0
    thermostats(hass, 21.0)
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"] is None

    # 22:00: the CCU lowers, a little late. The Sunday goes on until 23:00.
    await at(hass, freezer, "2026-12-25 21:03:00+00:00")
    thermostats(hass, 17.0)
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"] is None
    assert data(calls, "set_temperature")[-1]["temperature"] == 21.0


async def test_manual_change_on_a_holiday(hass, freezer, calls, christmas):  # noqa: F811
    # The value of the Friday, but turned by hand.
    await at(hass, freezer, "2026-12-25 05:30:00+00:00")
    thermostats(hass, 20.0)
    await tick(hass, freezer, 6)
    override = room_of(christmas)["override"]
    assert override["value"] == 20.0
    assert override["until"].startswith("2026-12-25T08:00")
    assert data(calls, "set_temperature") == []


async def test_manual_change_survives_the_weekday(
    hass,
    freezer,
    calls,  # noqa: F811
    christmas,
):
    await at(hass, freezer, "2026-12-25 04:30:00+00:00")
    thermostats(hass, 19.0)
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"]["value"] == 19.0
    await at(hass, freezer, "2026-12-25 05:00:05+00:00")
    thermostats(hass, 20.0)
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"]["value"] == 19.0
    assert data(calls, "set_temperature")[-1]["temperature"] == 19.0


async def test_back_to_automatic_on_a_holiday(hass, freezer, calls, christmas):  # noqa: F811
    await at(hass, freezer, "2026-12-25 05:30:00+00:00")
    thermostats(hass, 23.0, "heat")
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"]
    # Automatic at the device: it first shows the value of the Friday.
    thermostats(hass, 23.0, "auto")
    thermostats(hass, 20.0, "auto")
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"] is None
    # The writer runs a few seconds after the calculation.
    await tick(hass, freezer, 6)
    assert data(calls, "set_temperature")[-1]["temperature"] == 17.0


async def test_without_writing_the_weekday_is_no_change(
    hass,
    freezer,
    calls,  # noqa: F811
    christmas,
):
    await turn(hass, "turn_off", WRITE)
    await at(hass, freezer, "2026-12-25 05:00:05+00:00")
    thermostats(hass, 20.0)
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"] is None
    assert data(calls, "set_temperature") == []


async def test_presence_profile_on_a_holiday(hass, freezer, calls, christmas):  # noqa: F811
    # Everybody is away: P3 of the CCU is a Friday, the target a Sunday.
    person(hass, "not_home")
    await set_options(
        hass,
        freezer,
        christmas,
        persons=["person.a"],
        holiday_calendars=[CALENDAR],
    )
    await at(hass, freezer, "2026-12-25 08:00:00+00:00")
    await tick(hass, freezer, 6)
    assert room_of(christmas)["target"] == 19.5
    assert room_of(christmas)["reason"] == "presence_away"
    assert room_of(christmas)["holiday"]["like"] == "sunday"


async def test_days_survive_a_restart(hass, freezer, events, christmas):
    # The calendar is not there yet after the start.
    events.clear()
    assert await hass.config_entries.async_reload(christmas.entry_id)
    await hass.async_block_till_done()
    assert room_of(christmas)["reason"] == "plan_holiday_sunday"
    # Removed from the calendar: an ordinary day again.
    events[CALENDAR] = []
    hass.states.async_set(CALENDAR, "off", {"changed": True})
    await tick(hass, freezer, 6)
    assert room_of(christmas)["reason"] == "plan"


async def test_panel_sync_leaves_the_weekday(hass, freezer, calls, christmas):  # noqa: F811
    await turn(hass, "turn_on", "switch.hmip_wohnen_bedienteil_abgleich")
    await at(hass, freezer, "2026-12-25 05:00:05+00:00")
    # The group is already corrected when the panel reports the Friday.
    set_climate(
        hass, PANEL, 20.0, "auto", max_temp=22.0, **{**PRESETS, "schedule_data": PLAN}
    )
    await tick(hass, freezer, 6)
    assert room_of(christmas)["override"] is None
    assert {"entity_id": GROUP, "temperature": 20.0} not in data(
        calls, "set_temperature"
    )
