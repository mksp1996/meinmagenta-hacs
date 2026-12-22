"""Periodic updates, shared across every sensor."""
from datetime import timedelta
import logging

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import AccessRequired, Client, ConnectionError, RateLimited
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
        except AccessRequired:
            raise UpdateFailed('Data source requires authorization; check the official login/access') from None
        except RateLimited:
            raise UpdateFailed('Provider rate limited the request; next scheduled refresh only') from None
        except (ConnectionError, DataError):
            raise UpdateFailed("MeinMagenta source unavailable or invalid; check access and schema") from None
