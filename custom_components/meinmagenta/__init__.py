"""Unofficial MeinMagenta integration."""
from homeassistant.const import Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .client import Client
from .const import CONF_ENDPOINT, CONF_INTERVAL, CONF_LABEL, CONF_SOURCE, CONF_TOKEN, SOURCE_FIXEDLINE
from .coordinator import MeinMagentaCoordinator

PLATFORMS = [Platform.SENSOR]
FIXEDLINE_PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON]


async def async_setup_entry(hass, entry):
    data = entry.data
    if data[CONF_SOURCE] == SOURCE_FIXEDLINE:
        await hass.config_entries.async_forward_entry_setups(entry, FIXEDLINE_PLATFORMS)
        return True
    client = Client(async_get_clientsession(hass), data[CONF_SOURCE], data[CONF_LABEL],
                    data.get(CONF_ENDPOINT, ""), data.get(CONF_TOKEN, ""))
    coordinator = MeinMagentaCoordinator(hass, entry, client, data[CONF_INTERVAL])
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    platforms = FIXEDLINE_PLATFORMS if entry.data[CONF_SOURCE] == SOURCE_FIXEDLINE else PLATFORMS
    return await hass.config_entries.async_unload_platforms(entry, platforms)
