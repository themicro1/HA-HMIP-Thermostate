"""Windows of a room with their own glazing, motorized windows as contacts."""

from custom_components.ha_hmip_thermostate.core import shading, window_names
from custom_components.ha_hmip_thermostate.values import window_open
from homeassistant.core import State
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import area_registry as ar, entity_registry as er

from .test_integration import auto as auto, room_of, tick

ROOM = {
    "name": "Wohnen",
    "heating_type": "underfloor",
    "temperature_aggregation": "mean",
    "humidity_aggregation": "mean",
}


def test_windows_of_old_rooms():
    old = {"window_directions": "180, 0/35", "glazing": "triple"}
    assert shading.windows_of(old) == [
        shading.Window(180, 90, "triple"),
        shading.Window(0, 35, "triple"),
    ]
    assert shading.windows_of({"window_directions": "süd"}) == []
    stored = shading.window_items(shading.windows_of(old))
    assert shading.windows_of({"window_list": stored}) == shading.windows_of(old)


def test_motorized_window_counts_as_open():
    assert window_open(State("cover.roof", "open", {"current_position": 20}))
    assert not window_open(State("cover.roof", "closed", {"current_position": 0}))
    assert window_open(State("cover.roof", "opening"))
    assert not window_open(State("cover.roof", "unavailable"))
    assert window_open(State("binary_sensor.window", "on"))
    assert not window_open(State("binary_sensor.window", "off"))


async def _reconfigure(hass, entry, values):
    """Open the room menu: save at once, or go to the windows."""
    room = next(iter(entry.subentries.values()))
    flow = hass.config_entries.subentries
    result = await flow.async_init(
        (entry.entry_id, "room"),
        context={"source": "reconfigure", "subentry_id": room.subentry_id},
    )
    assert result["type"] is FlowResultType.MENU
    if not values.get("edit_windows"):
        result = await flow.async_configure(
            result["flow_id"], {"next_step_id": "room_save"}
        )
        return flow, result, room
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_sensors"}
    )
    result = await flow.async_configure(result["flow_id"], {})
    return flow, result, room


async def test_edit_windows(hass, freezer, entry):
    hass.config_entries.async_update_entry(entry, options={"glazing": "old_double"})
    await hass.async_block_till_done()
    flow, result, room = await _reconfigure(hass, entry, {"edit_windows": True})
    assert result["type"] is FlowResultType.MENU
    assert result["menu_options"] == ["window_suggest", "window_add", "windows_done"]
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_add"}
    )
    # Nothing chosen yet: the global glazing
    schema = result["data_schema"].schema
    default = next(k for k in schema if k == "glazing").default()
    assert default == "old_double"
    result = await flow.async_configure(
        result["flow_id"], {"azimuth": 180, "tilt": 90, "glazing": "triple"}
    )
    assert "180°" in result["description_placeholders"]["windows"]
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_add"}
    )
    # The glazing chosen last is preset.
    default = next(k for k in result["data_schema"].schema if k == "glazing").default()
    assert default == "triple"
    result = await flow.async_configure(
        result["flow_id"], {"azimuth": 0, "tilt": 35, "glazing": "solar_double"}
    )
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_add"}
    )
    result = await flow.async_configure(
        result["flow_id"], {"azimuth": 270, "tilt": 90, "glazing": "double"}
    )
    assert result["menu_options"] == [
        "window_suggest",
        "window_add",
        "window_remove",
        "windows_done",
    ]
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_remove"}
    )
    result = await flow.async_configure(result["flow_id"], {"remove": ["2"]})
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "windows_done"}
    )
    assert result["step_id"] == "reconfigure"
    # Opening the window page again keeps the removal.
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_sensors"}
    )
    result = await flow.async_configure(result["flow_id"], {})
    assert "270°" not in result["description_placeholders"]["windows"]
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "windows_done"}
    )
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "room_save"}
    )
    assert result["type"] is FlowResultType.ABORT
    await hass.async_block_till_done()
    room = entry.subentries[room.subentry_id]
    assert room.data["window_list"] == [
        {"azimuth": 180.0, "tilt": 90.0, "glazing": "triple"},
        {"azimuth": 0.0, "tilt": 35.0, "glazing": "solar_double"},
    ]
    assert "edit_windows" not in room.data

    # Changing the room without the windows keeps them.
    flow, result, room = await _reconfigure(hass, entry, {})
    assert result["type"] is FlowResultType.ABORT
    await hass.async_block_till_done()
    assert len(entry.subentries[room.subentry_id].data["window_list"]) == 2

    # Each window is calculated with its own glazing.
    hass.states.async_set("sun.sun", "above_horizon", {"elevation": 15, "azimuth": 180})
    await tick(hass, freezer, 61)
    windows = room_of(entry)["shading"]["windows"]
    assert [w["glazing"] for w in windows] == ["triple", "solar_double"]


async def test_old_text_becomes_list(hass, entry):
    room = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(
        entry, room, data={**room.data, "window_directions": "200", "glazing": "single"}
    )
    await hass.async_block_till_done()
    flow, result, room = await _reconfigure(hass, entry, {"edit_windows": True})
    assert "200°" in result["description_placeholders"]["windows"]
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "windows_done"}
    )
    assert result["step_id"] == "reconfigure"
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "room_save"}
    )
    await hass.async_block_till_done()
    data = entry.subentries[room.subentry_id].data
    assert data["window_list"] == [
        {"azimuth": 200.0, "tilt": 90.0, "glazing": "single"}
    ]
    assert "window_directions" not in data and "glazing" not in data


async def test_motorized_window_in_room(hass, freezer, auto):  # noqa: F811
    room = next(iter(auto.subentries.values()))
    hass.states.async_set("cover.roof", "closed", {"current_position": 0})
    hass.config_entries.async_update_subentry(
        auto, room, data={**room.data, "windows": ["cover.roof"]}
    )
    await hass.async_block_till_done()
    hass.states.async_set("cover.roof", "open", {"current_position": 30})
    await tick(hass, freezer, 90)
    assert room_of(auto)["windows"][0]["state"] == "on"
    assert room_of(auto)["target"] == 12.0


def test_window_names():
    entities = [
        ("cover.a", "O 4 Rolladen Fenster:Steuerung1"),
        ("cover.b", "O 4 Rolladen Tür:Steuerung1"),
        ("binary_sensor.c", "O 4 Fenster re Kontakt"),
        ("cover.d", "Bea Roller shutter Terrasse"),
        ("binary_sensor.e", "Terrasse geöffnet"),
        ("cover.f", "O 4 Rolladen Fenster2:Steuerung1"),
        ("cover.g", "Bea Jalousie"),
    ]
    found = window_names.suggest(entities, remove=["Bea"], fallback="Fenster")
    assert [(s.name, s.entity_ids) for s in found] == [
        ("Fenster re", ["cover.a", "binary_sensor.c"]),
        ("Tür", ["cover.b"]),
        ("Terrasse", ["cover.d", "binary_sensor.e"]),
        ("Fenster2", ["cover.f"]),
        ("Fenster 1", ["cover.g"]),
    ]
    # Windows entered already are not suggested again.
    found = window_names.suggest(entities[:3], known=["Fenster re"])
    assert [s.name for s in found] == ["Tür"]
    # A bare "Fenster" entered by hand hides no named window.
    found = window_names.suggest(entities[:3], known=["Fenster"])
    assert sorted(s.name for s in found) == ["Fenster re", "Tür"]
    # Own words
    assert (
        window_names.clean("Wohnen Markise Süd Antrieb", ["Wohnen"], ["Antrieb"])
        == "Süd"
    )
    assert window_names.same("Terasse", "Terassentür")
    assert not window_names.same("Fenster", "Tür")


async def test_suggest_windows(hass, freezer, entry):
    room = next(iter(entry.subentries.values()))
    areas = ar.async_get(hass)
    area = areas.async_get_or_create("1 - Wohnen")
    hass.config_entries.async_update_subentry(
        entry, room, data={**room.data, "area": area.id}
    )
    registry = er.async_get(hass)
    for domain, key, name, device_class in (
        ("cover", "shutter", "Wohnen Rollladen Süd", "shutter"),
        ("binary_sensor", "contact", "Wohnen Süd Kontakt", "window"),
        ("cover", "garage", "Garage", "garage"),
    ):
        entity = registry.async_get_or_create(
            domain, "test", key, suggested_object_id=key
        )
        registry.async_update_entity(entity.entity_id, area_id=area.id)
        hass.states.async_set(
            entity.entity_id,
            "closed",
            {"friendly_name": name, "device_class": device_class},
        )
    await hass.async_block_till_done()
    flow, result, room = await _reconfigure(hass, entry, {"edit_windows": True})
    assert result["menu_options"][0] == "window_suggest"
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_suggest"}
    )
    options = result["data_schema"].schema
    key = next(k for k in options if k == "suggestions")
    assert key.default() == ["0"]
    result = await flow.async_configure(result["flow_id"], {"suggestions": ["0"]})
    assert result["step_id"] == "window_add"
    default = next(
        k for k in result["data_schema"].schema if k == "window_name"
    ).default()
    assert default == "Süd"
    result = await flow.async_configure(
        result["flow_id"],
        {"window_name": "Süd", "azimuth": 180, "tilt": 90, "glazing": "double"},
    )
    # Nothing left to suggest: the step says why.
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "window_suggest"}
    )
    assert result["step_id"] == "window_suggest_none"
    assert result["description_placeholders"]["area"] == "1 - Wohnen"
    result = await flow.async_configure(result["flow_id"], {})
    assert "Süd" in result["description_placeholders"]["windows"]
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "windows_done"}
    )
    assert result["step_id"] == "reconfigure"
    result = await flow.async_configure(
        result["flow_id"], {"next_step_id": "room_save"}
    )
    await hass.async_block_till_done()
    item = entry.subentries[room.subentry_id].data["window_list"][0]
    assert item["name"] == "Süd"
    assert sorted(item["entities"]) == ["binary_sensor.contact", "cover.shutter"]


def test_window_without_sun_only_loses():
    basement = shading.Window(180, 90, "double", "Keller", (), sun=False)
    stored = shading.window_items([basement])
    assert stored[0]["sun"] is False
    assert shading.windows_of({"window_list": stored}) == [basement]
    args = {"cooling": False, "target": 21.0, "radiation": 600.0, "clouds": 0}
    # Sun from the south at noon: no gain, cold outside, so closed
    found = shading.recommend(
        [basement], 30, 180, room=20.0, outdoor=-5.0, brightness=80, **args
    )
    assert found.state == shading.CLOSED
    assert found.reason == "loss_exceeds_gain"
    assert found.gain == 0
    assert found.sunny_windows == ()
    # Mild outside: the loss is small, it stays open.
    found = shading.recommend(
        [basement], 30, 180, room=20.0, outdoor=19.0, brightness=80, **args
    )
    assert found.state == shading.OPEN
    # The same window with sun stays open for the gain.
    south = shading.Window(180, 90, "double")
    found = shading.recommend(
        [south], 30, 180, room=20.0, outdoor=-5.0, brightness=80, **args
    )
    assert found.state == shading.OPEN
