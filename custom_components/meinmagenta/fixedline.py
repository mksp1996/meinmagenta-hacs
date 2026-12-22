"""Read-only, event-driven mirrors of existing Home Assistant router entities."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_state_change_event

from .const import DOMAIN
from .fixedline_model import numeric_value, binary_value

ICONS = {
    "download_rate": "mdi:download-network", "upload_rate": "mdi:upload-network",
    "download_total": "mdi:download", "upload_total": "mdi:upload",
    "optical_rx": "mdi:laser-pointer", "optical_tx": "mdi:laser-pointer",
    "latency": "mdi:timer-outline", "telephony": "mdi:phone",
}

def device_info(entry):
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id + "_fixedline")},
        name=entry.title, manufacturer="MeinMagenta (unofficial)",
        model="Festnetz / local router measurements",
    )

class _TrackedSource:
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry, key, source):
        self._source = source
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_fixedline_{key}"
        self._attr_device_info = device_info(entry)
        if key in ICONS:
            self._attr_icon = ICONS[key]

    @property
    def _source_state(self):
        return self.hass.states.get(self._source)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        @callback
        def changed(event):
            self.async_write_ha_state()
        self.async_on_remove(async_track_state_change_event(self.hass, [self._source], changed))

    @property
    def extra_state_attributes(self):
        return {"source_entity": self._source}


class FixedlineNumericSensor(_TrackedSource, SensorEntity):
    @property
    def native_value(self):
        state = self._source_state
        return numeric_value(state.state if state else None)

    @property
    def available(self):
        return self.native_value is not None

    @property
    def native_unit_of_measurement(self):
        state = self._source_state
        # The source defines the unit: bit/s, Mbit/s, GiB, dBm, ms, etc.
        return state.attributes.get("unit_of_measurement") if state else None


class FixedlineBinarySensor(_TrackedSource, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self):
        state = self._source_state
        return binary_value(state.state if state else None)

    @property
    def available(self):
        return self.is_on is not None
