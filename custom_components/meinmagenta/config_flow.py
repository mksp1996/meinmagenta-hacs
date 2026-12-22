"""Configure direct Telekom Datapass access without a bridge."""
import hashlib
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .client import AccessRequired, Client, ConnectionError, RateLimited
from .const import (CONF_INTERVAL, CONF_LABEL, CONF_SOURCE, DEFAULT_INTERVAL,
                    DOMAIN, SOURCE_DATAPASS)
from .model import DataError


class MeinMagentaFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            label = user_input[CONF_LABEL].strip()
            if not label or len(label) > 100:
                errors[CONF_LABEL] = "invalid_label"
            else:
                try:
                    await Client(async_get_clientsession(self.hass), SOURCE_DATAPASS, label).fetch()
                except AccessRequired:
                    errors["base"] = "access_required"
                except RateLimited:
                    errors["base"] = "rate_limited"
                except (ConnectionError, DataError):
                    errors["base"] = "datapass_unavailable"
                else:
                    # Preserve the ID used by previous Datapass config entries.
                    await self.async_set_unique_id(SOURCE_DATAPASS + ":" + hashlib.sha256(b"").hexdigest())
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title=label, data={
                        CONF_SOURCE: SOURCE_DATAPASS,
                        CONF_LABEL: label,
                        CONF_INTERVAL: user_input[CONF_INTERVAL],
                    })
        schema = {
            vol.Required(CONF_LABEL, default="MeinMagenta"): str,
            vol.Required(CONF_INTERVAL, default=DEFAULT_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=5, max=1440)),
        }
        return self.async_show_form(step_id="user", data_schema=vol.Schema(schema), errors=errors)
