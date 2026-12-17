"""Valve opening of a room from group, floor heating actuator and TRV."""

from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import SupportsResponse
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .conftest import GROUP, PANEL, set_climate

FALMOT = "002CA4099D5839"
PANEL_SERIAL = "001CE4099DBF2A"


def _owner(hass):
    owner = MockConfigEntry(domain="homematicip_local")
    owner.add_to_hass(hass)
    return owner


def _device(hass, owner, serial, model, name):
    return dr.async_get(hass).async_get_or_create(
        config_entry_id=owner.entry_id,
        identifiers={("homematicip_local", serial)},
        model=model,
        name=name,
    )


def _climate(hass, device, entity_id, address, target=21.5):
    er.async_get(hass).async_get_or_create(
        "climate",
        "homematicip_local",
        entity_id,
        device_id=device.id,
        suggested_object_id=entity_id.split(".", 1)[1],
    )
    set_climate(hass, entity_id, target, address=address)


def _valve_sensor(hass, device, object_id, value, disabled=False):
    entry = er.async_get(hass).async_get_or_create(
        "sensor",
        "homematicip_local",
        f"{object_id}_1_level_sensor",
        device_id=device.id,
        suggested_object_id=object_id,
        translation_key="pipe_level",
        disabled_by=er.RegistryEntryDisabler.INTEGRATION if disabled else None,
    )
    if not disabled:
        hass.states.async_set(entry.entity_id, value, {"unit_of_measurement": "%"})
    return entry.entity_id


def _falmot(hass, owner, levels):
    """Actuator with a mode and one LEVEL entity per channel."""
    device = _device(hass, owner, FALMOT, "HmIPW-FALMOT-C12", "FBH Aktor")
    registry = er.async_get(hass)
    mode = registry.async_get_or_create(
        "select", "homematicip_local", "falmot_mode", device_id=device.id
    )
    hass.states.async_set(
        mode.entity_id, "heating", {"options": ["heating", "cooling"]}
    )
    found = {}
    for channel, value in levels.items():
        entry = registry.async_get_or_create(
            "number",
            "homematicip_local",
            f"falmot_level_{channel}",
            device_id=device.id,
            suggested_object_id=f"falmot_level_ch{channel}",
        )
        hass.states.async_set(
            entry.entity_id,
            value,
            {"address": f"{FALMOT}:{channel}", "parameter": "LEVEL"},
        )
        found[channel] = entry.entity_id
    return found


def _peers(hass, channels):
    """The CCU: the actuator and the given channels drive the panel."""
    calls = []

    async def peers(call):
        calls.append(dict(call.data))
        if "channel" in call.data:
            channel = call.data["channel"]
            linked = [f"{PANEL_SERIAL}:7"] if channel in channels else []
            return {f"{call.data['device_address']}:{channel}": linked}
        return {FALMOT: [f"{PANEL_SERIAL}:7"]}

    hass.services.async_register(
        "homematicip_local",
        "get_link_peers",
        peers,
        supports_response=SupportsResponse.ONLY,
    )
    return calls


async def _refresh(hass, entry):
    hub = entry.runtime_data
    await hub.falmot.async_refresh()
    hub.recalculate()
    await hass.async_block_till_done()
    return hub.data["rooms"][next(iter(entry.subentries))]["valves"]


async def test_no_valves(hass, entry):
    hub = entry.runtime_data
    room = hub.data["rooms"][next(iter(entry.subentries))]
    assert room["valves"] is None
    assert hass.states.get("sensor.hmip_wohnen_ventiloffnung").state == "unavailable"


async def test_one_falmot_only_the_largest(hass, entry):
    owner = _owner(hass)
    levels = _falmot(hass, owner, {3: 24.5, 4: 42.5, 5: 80.0})
    panel = _device(hass, owner, PANEL_SERIAL, "HmIPW-WTH", "Wandthermostat")
    hass.states.async_remove(PANEL)
    _climate(hass, panel, PANEL, f"{PANEL_SERIAL}:1")
    calls = _peers(hass, {3, 4})

    valves = await _refresh(hass, entry)
    # Channel 5 drives another room.
    assert {"device_address": FALMOT, "channel": 5} in calls
    assert valves["single"] is True
    assert valves["max"] == 42.5
    (item,) = valves["items"]
    assert item["kind"] == "falmot"
    assert item["name"] == "FBH Aktor"
    assert [(c["channel"], c["value"]) for c in item["channels"]] == [
        ("3", 24.5),
        ("4", 42.5),
    ]
    state = hass.states.get("sensor.hmip_wohnen_ventiloffnung")
    assert float(state.state) == 42.5
    assert state.attributes["sources"][0]["channels"] == {"3": 24.5, "4": 42.5}

    # A change of a channel is followed: it schedules a new calculation.
    hub = entry.runtime_data
    hass.states.async_set(
        levels[3], 60.0, {"address": f"{FALMOT}:3", "parameter": "LEVEL"}
    )
    assert hub._refresh._timer_task is not None  # noqa: SLF001
    hub.recalculate()
    room = hub.data["rooms"][next(iter(entry.subentries))]
    assert room["valves"]["max"] == 60.0


async def test_group_falmot_and_trv_all_and_max(hass, entry):
    owner = _owner(hass)
    _falmot(hass, owner, {3: 24.5})
    # The group with its own valve sensor
    group = _device(hass, owner, "INT0000018", "HmIP-HEATING", "Gruppe Bad")
    hass.states.async_remove(GROUP)
    _climate(hass, group, GROUP, "INT0000018:1")
    _valve_sensor(hass, group, "group_valve", 10.0)
    # The panel is a TRV with its own valve sensor
    trv = _device(hass, owner, PANEL_SERIAL, "HmIP-eTRV-2", "Heizkörper")
    hass.states.async_remove(PANEL)
    _climate(hass, trv, PANEL, f"{PANEL_SERIAL}:1")
    _valve_sensor(hass, trv, "trv_valve", 55.0)
    _peers(hass, {3})

    valves = await _refresh(hass, entry)
    assert valves["single"] is False
    assert valves["max"] == 55.0
    assert sorted((i["kind"], i["value"]) for i in valves["items"]) == [
        ("falmot", 24.5),
        ("group", 10.0),
        ("trv", 55.0),
    ]


async def test_group_and_one_trv_is_single(hass, entry):
    owner = _owner(hass)
    group = _device(hass, owner, "INT0000018", "HmIP-HEATING", "Gruppe Bad")
    hass.states.async_remove(GROUP)
    _climate(hass, group, GROUP, "INT0000018:1")
    _valve_sensor(hass, group, "group_valve", 30.0)
    trv = _device(hass, owner, PANEL_SERIAL, "HmIP-eTRV-2", "Heizkörper")
    hass.states.async_remove(PANEL)
    _climate(hass, trv, PANEL, f"{PANEL_SERIAL}:1")
    _valve_sensor(hass, trv, "trv_valve", 35.0)

    valves = await _refresh(hass, entry)
    assert valves["single"] is True
    assert valves["max"] == 35.0
    assert len(valves["items"]) == 2


async def test_disabled_sensor_is_reported(hass, entry):
    owner = _owner(hass)
    trv = _device(hass, owner, PANEL_SERIAL, "HMIP-eTRV", "etrv Test")
    hass.states.async_remove(PANEL)
    _climate(hass, trv, PANEL, f"{PANEL_SERIAL}:1")
    sensor = _valve_sensor(hass, trv, "etrv_valve", None, disabled=True)

    valves = await _refresh(hass, entry)
    assert valves["items"] == []
    assert valves["disabled"] == [sensor]
    assert valves["max"] is None


async def test_disabled_sensor_is_watched(hass, entry):
    """Once enabled, the sensor reports without a reload."""
    owner = _owner(hass)
    trv = _device(hass, owner, PANEL_SERIAL, "HMIP-eTRV", "etrv Test")
    hass.states.async_remove(PANEL)
    _climate(hass, trv, PANEL, f"{PANEL_SERIAL}:1")
    sensor = _valve_sensor(hass, trv, "etrv_valve", None, disabled=True)
    assert sensor in entry.runtime_data._watched_entities()  # noqa: SLF001


async def test_disabled_group_without_trv_is_not_named(hass, entry):
    """With a FALMOT alone the group reports nothing: no hint for it."""
    owner = _owner(hass)
    _falmot(hass, owner, {3: 20.0})
    group = _device(hass, owner, "INT0000017", "HmIP-HEATING", "Gruppe Flur")
    hass.states.async_remove(GROUP)
    _climate(hass, group, GROUP, "INT0000017:1")
    group_sensor = _valve_sensor(hass, group, "group_valve", None, disabled=True)
    panel = _device(hass, owner, PANEL_SERIAL, "HmIPW-WTH", "Wandthermostat")
    hass.states.async_remove(PANEL)
    _climate(hass, panel, PANEL, f"{PANEL_SERIAL}:1")
    _peers(hass, {3})

    valves = await _refresh(hass, entry)
    assert valves["disabled"] == []
    assert [i["kind"] for i in valves["items"]] == ["falmot"]

    # With a TRV in the room the group reports, so it is named.
    hass.states.async_remove(PANEL)
    er.async_get(hass).async_remove(PANEL)
    trv = _device(hass, owner, "000397098A3C05", "HMIP-eTRV", "etrv Test")
    _climate(hass, trv, PANEL, "000397098A3C05:1")
    trv_sensor = _valve_sensor(hass, trv, "etrv_valve", None, disabled=True)
    valves = await _refresh(hass, entry)
    assert valves["disabled"] == sorted([group_sensor, trv_sensor])
