"""Switch platform for Heating Curve Calculator."""
import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
    DOMAIN,
    CONF_ROOM_SENSOR,
    DEFAULT_ROOM_FEEDBACK,
    SW_VERSION,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Heating Curve switch entities from a config entry.

    The room temperature feedback switch only makes sense when a room sensor
    is configured, so it is only created in that case (matching the
    Room Influence number entity).
    """
    if not config_entry.data.get(CONF_ROOM_SENSOR):
        return

    async_add_entities([RoomFeedbackSwitch(hass, config_entry)], True)


class RoomFeedbackSwitch(SwitchEntity, RestoreEntity):
    """Representation of the room temperature feedback switch."""

    _attr_has_entity_name = True
    _attr_icon = "mdi:home-thermometer-outline"
    _attr_translation_key = "room_feedback"

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the switch entity."""
        self.hass = hass
        self._config_entry = config_entry

        device_name = config_entry.data.get(CONF_NAME, "Heating Curve")
        self._attr_unique_id = f"{config_entry.entry_id}_room_feedback"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, config_entry.entry_id)},
            "name": device_name,
            "manufacturer": "Custom",
            "model": "Heating Curve Calculator",
            "sw_version": SW_VERSION,
        }

        # Overridden with the restored value in async_added_to_hass, if any
        self._attr_is_on = DEFAULT_ROOM_FEEDBACK

    async def async_added_to_hass(self) -> None:
        """Restore last known value when entity is added to hass."""
        await super().async_added_to_hass()

        last_state = await self.async_get_last_state()
        if (
            last_state is not None
            and last_state.state not in (None, "unknown", "unavailable")
        ):
            self._attr_is_on = last_state.state == "on"
            _LOGGER.debug("Restored room_feedback to %s", self._attr_is_on)

        entry_data = self.hass.data[DOMAIN][self._config_entry.entry_id]
        entry_data["state"]["room_feedback"] = self._attr_is_on

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the room temperature feedback on."""
        await self._set_state(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the room temperature feedback off."""
        await self._set_state(False)

    async def _set_state(self, value: bool) -> None:
        """Apply a new switch state and notify the rest of the integration."""
        entry_data = self.hass.data[DOMAIN][self._config_entry.entry_id]
        entry_data["state"]["room_feedback"] = value
        self._attr_is_on = value
        self.async_write_ha_state()

        self.hass.bus.async_fire(
            f"{DOMAIN}_parameter_changed",
            {
                "entry_id": self._config_entry.entry_id,
                "parameter": "room_feedback",
                "value": value,
            },
        )

    async def async_update(self) -> None:
        """Update the entity."""
        entry_data = self.hass.data[DOMAIN][self._config_entry.entry_id]
        self._attr_is_on = entry_data["state"].get(
            "room_feedback", DEFAULT_ROOM_FEEDBACK
        )
