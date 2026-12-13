"""Heating or cooling per room from the floor heating actuator."""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import SupportsResponse
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import PANEL, set_climate


def _actuator(hass, mode="heating"):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=owner.entry_id,
        identifiers={("homematicip_local", "002CA4099D5839")},
        model="HmIPW-FALMOT-C12",
    )
    entity = er.async_get(hass).async_get_or_create(
        "select",
        "homematicip_local",
        "falmot_mode",
        device_id=device.id,
        suggested_object_id="falmot_mode",
    )
    hass.states.async_set(entity.entity_id, mode, {"options": ["heating", "cooling"]})
    calls = []

    async def peers(call):
        calls.append(call.data["device_id"])
        return {"002CA4099D5839": ["001CE4099DBF2A:7", "001CE4099DBF2A:7"]}

    hass.services.async_register(
        "homematicip_local",
        "get_link_peers",
        peers,
        supports_response=SupportsResponse.ONLY,
    )
    return entity.entity_id, calls


async def test_room_follows_its_actuator(hass, entry):
    hub = entry.runtime_data
    room_id = next(iter(entry.subentries))
    assert hub.room_mode(room_id) == ("heating", "global", None)

    mode, calls = _actuator(hass)
    # The panel is linked to the actuator.
    set_climate(hass, PANEL, 21.5, max_temp=22.0, address="001CE4099DBF2A:1")
    await hub.falmot.async_refresh()
    await hass.async_block_till_done()
    assert calls
    assert hub.room_mode(room_id) == ("heating", "falmot", mode)

    hass.states.async_set(mode, "cooling", {"options": ["heating", "cooling"]})
    await hass.async_block_till_done()
    assert hub.room_mode(room_id)[0] == "cooling"
    hub.recalculate()
    room = hub.data["rooms"][room_id]
    assert (room["mode"], room["mode_source"]) == ("cooling", "falmot")
    # The actuator switches the thermostats itself: nothing to write.
    assert not [
        c
        for c in hass.services.async_services().get("homematicip_local", {})
        if c == "set_device_value"
    ]
    # The global mode stays heating.
    assert hub.mode == "heating"

    # Cooling off for the room: it never cools.
    room = entry.subentries[room_id]
    hass.config_entries.async_update_subentry(
        entry, room, data={**room.data, "cooling": False}
    )
    await hass.async_block_till_done()
    hub = entry.runtime_data
    assert hub.room_mode(room_id) == ("heating", "off", None)


async def test_room_alone_has_its_own_entity(hass, entry):
    room_id = next(iter(entry.subentries))
    room = entry.subentries[room_id]
    hass.states.async_set("input_boolean.ac", "on")
    hass.config_entries.async_update_subentry(
        entry,
        room,
        data={
            **room.data,
            "cooling_mode": "alone",
            "room_mode_entity": "input_boolean.ac",
        },
    )
    await hass.async_block_till_done()
    hub = entry.runtime_data
    assert hub.room_mode(room_id) == ("cooling", "alone", "input_boolean.ac")


async def test_cooling_page_only_when_on(hass, entry):
    flow = hass.config_entries.subentries
    room_id = next(iter(entry.subentries))
    result = await flow.async_init(
        (entry.entry_id, "room"),
        context={"source": "reconfigure", "subentry_id": room_id},
    )
    assert "cooling" in result["menu_options"]
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "cooling"})
    keys = [str(k) for k in result["data_schema"].schema]
    assert keys == ["cooling_mode", "room_mode_entity", "dew_margin"]
    assert "Kein FALMOT" in result["description_placeholders"]["source"]
    result = await flow.async_configure(result["flow_id"], {"cooling_mode": "group"})
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "general"})
    result = await flow.async_configure(
        result["flow_id"],
        {
            "name": "Wohnen",
            "climate": "climate.group",
            "heating_type": "underfloor",
            "cooling": False,
        },
    )
    assert "cooling" not in result["menu_options"]


async def test_contacts_linked_in_the_ccu(hass, entry):
    hub = entry.runtime_data
    room_id = next(iter(entry.subentries))
    _actuator(hass)

    async def peers(call):
        return {"001CE4099DBF2A": ["00109D89A43CC6:1"]}

    hass.services.async_register(
        "homematicip_local",
        "get_link_peers",
        peers,
        supports_response=SupportsResponse.ONLY,
    )
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=owner.entry_id, identifiers={("homematicip_local", "panel")}
    )
    # The panel as a device of Homematic IP Local
    hass.states.async_remove(PANEL)
    er.async_get(hass).async_get_or_create(
        "climate",
        "homematicip_local",
        "panel",
        device_id=device.id,
        suggested_object_id="panel",
    )
    set_climate(hass, PANEL, 21.5, max_temp=22.0, address="001CE4099DBF2A:1")
    hass.states.async_set(
        "binary_sensor.contact",
        "off",
        {
            "device_class": "window",
            "address": "00109D89A43CC6:1",
            "friendly_name": "Kontakt",
        },
    )
    await hub.falmot.async_refresh()
    data = entry.subentries[room_id].data
    assert hub.falmot.contacts(hub._thermostats(data)) == ["binary_sensor.contact"]

    flow = hass.config_entries.subentries
    result = await flow.async_init(
        (entry.entry_id, "room"),
        context={"source": "reconfigure", "subentry_id": room_id},
    )
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_sensors"}
    )
    assert "Kontakt" in result["description_placeholders"]["source"]


async def test_open_linked_window_is_not_manual(hass, freezer, entry):
    """The CCU lowers the group for a linked contact: that is no manual change."""
    from .conftest import GROUP
    from .test_integration import room_of, tick

    freezer.move_to("2026-12-11 11:00:00+00:00")
    hub = entry.runtime_data

    async def peers(call):
        return {"001CE4099DBF2A": ["00109D89A43CC6:1"]}

    hass.services.async_register(
        "homematicip_local",
        "get_link_peers",
        peers,
        supports_response=SupportsResponse.ONLY,
    )
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=owner.entry_id, identifiers={("homematicip_local", "panel")}
    )
    hass.states.async_remove(PANEL)
    er.async_get(hass).async_get_or_create(
        "climate",
        "homematicip_local",
        "panel",
        device_id=device.id,
        suggested_object_id="panel",
    )
    set_climate(hass, PANEL, 20.0, address="001CE4099DBF2A:1")
    set_climate(hass, GROUP, 20.0, state="auto")
    hass.states.async_set(
        "binary_sensor.contact",
        "off",
        {"device_class": "window", "address": "00109D89A43CC6:1"},
    )
    await hub.falmot.async_refresh()
    await tick(hass, freezer, 61)
    # Opened: the CCU sets the window temperature at once.
    hass.states.async_set(
        "binary_sensor.contact",
        "on",
        {"device_class": "window", "address": "00109D89A43CC6:1"},
    )
    set_climate(hass, GROUP, 12.0, state="auto")
    await tick(hass, freezer, 61)
    room = room_of(entry)
    assert room["reason"] == "window"
    assert "binary_sensor.contact" in [w["entity_id"] for w in room["windows"]]
    # Closed again: back to the plan, nothing manual left.
    hass.states.async_set(
        "binary_sensor.contact",
        "off",
        {"device_class": "window", "address": "00109D89A43CC6:1"},
    )
    set_climate(hass, GROUP, 20.0, state="auto")
    await tick(hass, freezer, 61)
    assert room_of(entry)["reason"] == "plan"
