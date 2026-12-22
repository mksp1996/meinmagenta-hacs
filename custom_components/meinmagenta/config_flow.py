"""Configure direct Datapass or local fixed-line measurements; no JSON bridge."""
import hashlib
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig

from .client import AccessRequired, Client, ConnectionError, RateLimited
from .const import (CONF_INTERVAL, CONF_LABEL, CONF_SOURCE, DEFAULT_INTERVAL,
                    DOMAIN, SOURCE_DATAPASS, SOURCE_FIXEDLINE,
                    FIXEDLINE_NUMERIC_FIELDS, FIXEDLINE_BINARY_FIELDS)
from .model import DataError
from .fixedline_model import valid_entity_id


class MeinMagentaFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            if user_input[CONF_SOURCE] == SOURCE_FIXEDLINE:
                return await self.async_step_fixedline()
            return await self.async_step_datapass()
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_SOURCE, default=SOURCE_FIXEDLINE): vol.In({
                SOURCE_FIXEDLINE: "Festnetz / Router-Sensoren",
                SOURCE_DATAPASS: "Mobilfunk / Datapass",
            })
        }))

    async def async_step_fixedline(self, user_input=None):
        errors = {}
        if user_input is not None:
            label = user_input[CONF_LABEL].strip()
            if not label or len(label) > 100:
                errors[CONF_LABEL] = "invalid_label"
            data = {CONF_SOURCE: SOURCE_FIXEDLINE, CONF_LABEL: label}
            registry = er.async_get(self.hass)
            for key, domain in [(k, "sensor") for k in FIXEDLINE_NUMERIC_FIELDS] + [(k, "binary_sensor") for k in FIXEDLINE_BINARY_FIELDS]:
                entity_id = user_input.get(key)
                if not entity_id:
                    continue
                if not valid_entity_id(entity_id, domain):
                    errors[key] = "invalid_source_entity"
                    continue
                registry_entry = registry.async_get(entity_id)
                if (registry_entry and registry_entry.platform == DOMAIN) or self.hass.states.get(entity_id) is None:
                    errors[key] = "invalid_source_entity"
                    continue
                data[key] = entity_id
            if not errors:
                await self.async_set_unique_id(SOURCE_FIXEDLINE)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=label, data=data)
        schema = {vol.Required(CONF_LABEL, default="Telekom Festnetz"): str}
        for key in FIXEDLINE_NUMERIC_FIELDS:
            schema[vol.Optional(key)] = EntitySelector(EntitySelectorConfig(domain="sensor"))
        for key in FIXEDLINE_BINARY_FIELDS:
            schema[vol.Optional(key)] = EntitySelector(EntitySelectorConfig(domain="binary_sensor"))
        return self.async_show_form(step_id="fixedline", data_schema=vol.Schema(schema), errors=errors)

    async def async_step_datapass(self, user_input=None):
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
        return self.async_show_form(step_id="datapass", data_schema=vol.Schema(schema), errors=errors)
