"""Watchdog in the CCU.

Home Assistant sets a system variable every 2 minutes. A CCU program checks
how old it is. Without a heartbeat for some minutes it puts every group and
panel back on P1 in automatic mode and sets a second variable. Home Assistant
reports that when it is back.
"""

from __future__ import annotations

from datetime import datetime
import logging
from typing import TYPE_CHECKING
import unicodedata

from homeassistant.components import persistent_notification
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_time_change

from .const import (
    CONF_CLIMATE,
    CONF_PANELS,
    CONF_WATCHDOG_MINUTES,
    DEFAULTS,
    DOMAIN,
    SWITCH_WATCHDOG,
)

if TYPE_CHECKING:
    from .hub import Hub

_LOGGER = logging.getLogger(__name__)
HMIP = "homematicip_local"
HEARTBEAT = "HMIP_Thermostate_Heartbeat"
TRIGGERED = "HMIP_Thermostate_Watchdog"
NOTIFICATION = f"{DOMAIN}_watchdog"
PROBLEM = f"{DOMAIN}_watchdog_problem"


def ccu_name(hass: HomeAssistant, entity_id: str) -> str | None:
    """Return the name of a channel in the CCU, e.g. HmIP-RF.0001:1."""
    state = hass.states.get(entity_id)
    if state is None:
        return None
    interface = state.attributes.get("interface_id")
    address = state.attributes.get("address")
    if not interface or not address:
        return None
    # "openccu-HmIP-RF" is the connection, "HmIP-RF" the interface
    return f"{str(interface).split('-', 1)[-1]}.{address}"


def _ascii(text: str) -> str:
    """The CCU only understands plain characters reliably."""
    for a, b in (
        ("ä", "ae"),
        ("ö", "oe"),
        ("ü", "ue"),
        ("Ä", "Ae"),
        ("Ö", "Oe"),
        ("Ü", "Ue"),
        ("ß", "ss"),
        ("·", "/"),
    ):
        text = text.replace(a, b)
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()


def script(hub: Hub) -> str:
    """Return the program for the CCU."""
    minutes = hub.config_entry.options.get(
        CONF_WATCHDOG_MINUTES, DEFAULTS[CONF_WATCHDOG_MINUTES]
    )
    lines = []
    for sub in hub.rooms.values():
        for entity_id in (sub.data[CONF_CLIMATE], *sub.data.get(CONF_PANELS, [])):
            if name := ccu_name(hub.hass, entity_id):
                lines += [
                    f"    ! {_ascii(sub.title)}",
                    f'    o = dom.GetObject("{name}.ACTIVE_PROFILE"); if (o) {{ o.State(1); }}',
                    f'    o = dom.GetObject("{name}.CONTROL_MODE"); if (o) {{ o.State(0); }}',
                ]
    channels = "\n".join(lines)
    return f"""! HA HMIP Thermostate: Watchdog
! Jede Minute ausfuehren. Ohne Herzschlag von Home Assistant fuer
! {minutes:g} Minuten kommen alle Gruppen und Bedienteile auf P1 und Automatik.
object vars = dom.GetObject(ID_SYSTEM_VARIABLES);
object beat = vars.Get("{HEARTBEAT}");
object done = vars.Get("{TRIGGERED}");
object o;
if (beat && done) {{
  integer age = system.Date("%F %X").ToTime().ToInteger() - beat.Timestamp().ToInteger();
  if ((age > {int(float(minutes) * 60)}) && (!done.Value())) {{
{channels}
    done.State(true);
  }}
}}

"""


class Watchdog:
    """Heartbeat for the CCU program."""

    def __init__(self, hass: HomeAssistant, hub: Hub) -> None:
        """Initialize."""
        self.hass = hass
        self._hub = hub
        self._count = 0
        self._reported = False

    @callback
    def async_start(self) -> CALLBACK_TYPE:
        """Beat every 2 minutes."""
        return async_track_time_change(self.hass, self._beat, minute="/2", second=30)

    def _entry_id(self) -> str | None:
        entries = self.hass.config_entries.async_loaded_entries(HMIP)
        return entries[0].entry_id if entries else None

    async def _read(self, entry_id: str, name: str) -> str:
        response = await self.hass.services.async_call(
            HMIP,
            "get_variable_value",
            {"entry_id": entry_id, "name": name},
            blocking=True,
            return_response=True,
        )
        # Homematic(IP) Local answers {"result": "true"}, "" if it does not exist
        value = (
            response.get("result", response.get("value"))
            if isinstance(response, dict)
            else response
        )
        return "" if value is None else str(value)

    async def _beat(self, _now: datetime | None = None) -> None:
        if not self._hub.switch(SWITCH_WATCHDOG):
            persistent_notification.async_dismiss(self.hass, PROBLEM)
            return
        entry_id = self._entry_id()
        if entry_id is None:
            self._problem("Homematic(IP) Local ist nicht geladen.")
            return
        self._count = (self._count + 1) % 1000
        try:
            await self.hass.services.async_call(
                HMIP,
                "set_variable_value",
                {"entry_id": entry_id, "name": HEARTBEAT, "value": str(self._count)},
                blocking=True,
            )
            beat = await self._read(entry_id, HEARTBEAT)
            triggered = await self._read(entry_id, TRIGGERED)
        except HomeAssistantError as err:
            _LOGGER.warning("Watchdog heartbeat failed: %s", err)
            self._problem(f"Der Herzschlag konnte nicht gesetzt werden: {err}")
            return
        missing = [
            name
            for name, value in ((HEARTBEAT, beat), (TRIGGERED, triggered))
            if not value
        ]
        if missing:
            self._problem(
                "In der CCU fehlen die Systemvariablen "
                + " und ".join(f"`{name}`" for name in missing)
                + ". Bitte genau so anlegen: `"
                + HEARTBEAT
                + "` als Zahl, `"
                + TRIGGERED
                + "` als Logikwert."
            )
            return
        if self._reported:
            persistent_notification.async_dismiss(self.hass, PROBLEM)
            self._reported = False
        if triggered.lower() in ("true", "1"):
            await self._triggered(entry_id)

    def _problem(self, text: str) -> None:
        """Tell the user that the watchdog does not work."""
        self._reported = True
        persistent_notification.async_create(
            self.hass,
            text + " Solange schützt der Watchdog nicht.",
            title="HA HMIP Thermostate: Watchdog arbeitet nicht",
            notification_id=PROBLEM,
        )

    async def _triggered(self, entry_id: str) -> None:
        """The CCU took over. Tell the user and take over again."""
        persistent_notification.async_create(
            self.hass,
            "Die CCU hatte längere Zeit keinen Herzschlag von Home Assistant und hat "
            "alle Gruppen auf P1 und Automatik gestellt. HA HMIP Thermostate stellt "
            "den richtigen Zustand jetzt wieder her.",
            title="HA HMIP Thermostate: Watchdog ausgelöst",
            notification_id=NOTIFICATION,
        )
        try:
            await self.hass.services.async_call(
                HMIP,
                "set_variable_value",
                {"entry_id": entry_id, "name": TRIGGERED, "value": "false"},
                blocking=True,
            )
        except HomeAssistantError as err:
            _LOGGER.warning("Could not reset the watchdog: %s", err)
        self._hub.recalculate()
