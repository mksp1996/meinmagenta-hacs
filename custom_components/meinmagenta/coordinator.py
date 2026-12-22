"""Periodic updates, shared across every sensor."""
from datetime import timedelta
import logging

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import Client, ConnectionError
from .const import DOMAIN
from .model import Account, DataError

_LOGGER = logging.getLogger(__name__)


class MeinMagentaCoordinator(DataUpdateCoordinator[Account]):
    def __init__(self, hass, entry, client: Client, interval: int):
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN,
                         update_interval=timedelta(minutes=interval))
        self.client = client

    async def _async_update_data(self) -> Account:
        try:
            return await self.client.fetch()
        except (ConnectionError, DataError):
            raise UpdateFailed("MeinMagenta source unavailable or invalid; check access and schema") from None
