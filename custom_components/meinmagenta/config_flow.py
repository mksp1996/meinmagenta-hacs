"""Set up Datapass or a user-managed account bridge in Home Assistant."""
import hashlib
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .client import AccessRequired, Client, ConnectionError, RateLimited, validate_endpoint
from .const import (CONF_ENDPOINT, CONF_INTERVAL, CONF_LABEL, CONF_SOURCE, CONF_TOKEN,
                    DEFAULT_INTERVAL, DOMAIN, SOURCE_BRIDGE, SOURCE_DATAPASS)
from .model import DataError


class MeinMagentaFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            if user_input[CONF_SOURCE] == SOURCE_DATAPASS:
                return await self.async_step_datapass()
            return await self.async_step_bridge()
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_SOURCE, default=SOURCE_DATAPASS): vol.In({
                SOURCE_DATAPASS: "Telekom Datapass (Mobilfunkverbindung)",
                SOURCE_BRIDGE: "Erweiterte Option: eigene JSON-Bridge (kein Telekom-Login)",
            })
        }))

    async def async_step_datapass(self, user_input=None):
        return await self._source_step(SOURCE_DATAPASS, user_input)

    async def async_step_bridge(self, user_input=None):
        return await self._source_step(SOURCE_BRIDGE, user_input)

    async def _source_step(self, source, user_input):
        errors = {}
        if user_input is not None:
            label = user_input[CONF_LABEL].strip()
            endpoint = user_input.get(CONF_ENDPOINT, "").strip()
            token = user_input.get(CONF_TOKEN, "").strip()
            if not label or len(label) > 100:
                errors[CONF_LABEL] = "invalid_label"
            if source == SOURCE_BRIDGE:
                try:
                    endpoint = validate_endpoint(endpoint, token)
                except ValueError:
                    errors[CONF_ENDPOINT] = "invalid_endpoint"
            if not errors:
                try:
                    await Client(async_get_clientsession(self.hass), source, label, endpoint, token).fetch()
                except AccessRequired:
                    errors["base"] = "access_required"
                except RateLimited:
                    errors["base"] = "rate_limited"
                except ConnectionError:
                    errors["base"] = "datapass_unavailable" if source == SOURCE_DATAPASS else "cannot_connect"
                except DataError:
                    errors["base"] = "invalid_data"
                else:
                    unique = source + ":" + hashlib.sha256(endpoint.encode()).hexdigest()
                    await self.async_set_unique_id(unique)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(title=label, data={
                        CONF_SOURCE: source, CONF_LABEL: label,
                        CONF_INTERVAL: user_input[CONF_INTERVAL],
                        CONF_ENDPOINT: endpoint, CONF_TOKEN: token,
                    })
        schema = {
            vol.Required(CONF_LABEL, default="MeinMagenta"): str,
            vol.Required(CONF_INTERVAL, default=DEFAULT_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=5, max=1440)),
        }
        if source == SOURCE_BRIDGE:
            schema[vol.Required(CONF_ENDPOINT)] = str
            schema[vol.Optional(CONF_TOKEN)] = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))
        return self.async_show_form(step_id=source, data_schema=vol.Schema(schema), errors=errors)
