"""Raise in steps, guests and calendars."""

from .conftest import GROUP, set_climate
from .test_integration import (  # noqa: F401
    auto,
    room_of,
    set_options,
    tick,
)


async def room_data(hass, entry, **data):
    room = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(entry, room, data={**room.data, **data})
    await hass.async_block_till_done()


def measured(hass, value):
    set_climate(hass, GROUP, 20.0, "auto", current_temperature=value)


async def test_raise_in_steps(hass, freezer, auto):  # noqa: F811
    hass.states.async_set("binary_sensor.ems", "on")
    await set_options(hass, freezer, auto, surplus_entity="binary_sensor.ems")
    await room_data(hass, auto, surplus_max=22.5)
    measured(hass, 20.0)
    await tick(hass, freezer, 61)
    hub = auto.runtime_data
    assert room_of(auto)["target"] == 21.0
    assert room_of(auto)["reason"] == "surplus_stage"
    assert hub.data["surplus"] == {
        "active": True,
        "stage": 1,
        "raised": 1,
        "reached": 0,
    }
    assert hub.data["heat_pump_raise"] is True
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · EMS wärmer, Stufe 1"

    # Not warm enough yet: the step stays.
    await tick(hass, freezer, 61)
    assert room_of(auto)["target"] == 21.0

    # Half of the rooms reached their target: the next step follows.
    measured(hass, 21.0)
    await tick(hass, freezer, 61)
    assert hub.data["surplus"]["stage"] == 2
    assert room_of(auto)["target"] == 22.0

    # The maximum of the room ends the steps.
    measured(hass, 22.0)
    await tick(hass, freezer, 61)
    assert room_of(auto)["target"] == 22.5
    measured(hass, 22.5)
    await tick(hass, freezer, 61)
    await tick(hass, freezer, 61)
    assert hub.data["surplus"]["stage"] == 3
    assert hub.data["heat_pump_raise"] is False

    # Survives a restart
    assert await hass.config_entries.async_reload(auto.entry_id)
    await hass.async_block_till_done()
    assert auto.runtime_data.situation.stage == 3

    # The energy management is done.
    hass.states.async_set("binary_sensor.ems", "off")
    await tick(hass, freezer, 61)
    assert auto.runtime_data.situation.stage == 0
    assert room_of(auto)["target"] == 20.0


async def test_guests_count_as_present(hass, freezer, auto):  # noqa: F811
    hass.states.async_set("calendar.guests", "off")
    hass.states.async_set("person.a", "not_home", {"friendly_name": "A"})
    await set_options(
        hass, freezer, auto, persons=["person.a"], guest_calendar="calendar.guests"
    )
    await room_data(hass, auto, guests=True)
    await tick(hass, freezer, 61)
    assert room_of(auto)["reason"] == "presence_away"
    hass.states.async_set("calendar.guests", "on")
    await tick(hass, freezer, 5)
    assert room_of(auto)["reason"] == "plan"
    assert room_of(auto)["guests"] is True
    # Rooms without the mark are not affected.
    await room_data(hass, auto, guests=False)
    await tick(hass, freezer, 61)
    assert room_of(auto)["reason"] == "presence_away"


async def test_vacation_calendar(hass, freezer, auto):  # noqa: F811
    hass.states.async_set("calendar.vacation", "off")
    await set_options(hass, freezer, auto, vacation_calendar="calendar.vacation")
    assert room_of(auto)["target"] == 20.0
    hass.states.async_set("calendar.vacation", "on")
    await tick(hass, freezer, 5)
    assert room_of(auto)["target"] == 17.0
    assert auto.runtime_data.data["vacation"] is True
    assert auto.runtime_data.data["calendars"] == {"vacation": "on"}


async def test_reason_names_room_persons_and_raise(hass, freezer, auto):  # noqa: F811
    hass.states.async_set("binary_sensor.ems", "off")
    hass.states.async_set("person.a", "home", {"friendly_name": "Anna Muster"})
    hass.states.async_set("person.b", "not_home", {"friendly_name": "Bea Muster"})
    await set_options(
        hass,
        freezer,
        auto,
        persons=["person.a", "person.b"],
        surplus_entity="binary_sensor.ems",
    )
    # Only the person of the room counts, and the text names her.
    await room_data(hass, auto, room_persons=["person.b"])
    await tick(hass, freezer, 61)
    assert room_of(auto)["reason"] == "presence_away"
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · Bea weg −1,5"

    # The energy management adds on top, the text shows it as well.
    hass.states.async_set("binary_sensor.ems", "on")
    await tick(hass, freezer, 61)
    assert room_of(auto)["target"] == 19.5
    assert room_of(auto)["reason_params"]["surplus"] == {"value": 1.0, "stage": None}
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · Bea weg −1,5 · EMS +1,0"

    # In steps up to a maximum
    await room_data(hass, auto, surplus_max=22.5)
    await tick(hass, freezer, 61)
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · Bea weg −1,5 · EMS Stufe 1"

    # Without persons of its own the room keeps “alle weg”.
    await room_data(hass, auto, room_persons=[])
    hass.states.async_set("person.a", "not_home", {"friendly_name": "Anna Muster"})
    hass.states.async_set("binary_sensor.ems", "off")
    await tick(hass, freezer, 61)
    text = hass.states.get("sensor.hmip_wohnen_grund").state
    assert text == "Plan 20,0 · alle weg −1,5"
