"""Local connection and telephone registration status."""
from .const import FIXEDLINE_BINARY_FIELDS
from .fixedline import FixedlineBinarySensor

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([FixedlineBinarySensor(entry, key, entry.data[key])
                        for key in FIXEDLINE_BINARY_FIELDS if entry.data.get(key)])
