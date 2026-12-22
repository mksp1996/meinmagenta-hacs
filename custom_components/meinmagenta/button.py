"""Open official Telekom self-service via a local notification; never submit a ticket."""
from homeassistant.components.button import ButtonEntity

from .const import (TELEKOM_REPORT_URL, TELEKOM_STATUS_URL, TELEKOM_CONTRACTS_URL,
                    TELEKOM_BILLING_URL)
from .fixedline import device_info

ACTIONS = {
    "report_fault": ("mdi:alert-circle-outline", TELEKOM_REPORT_URL),
    "fault_status": ("mdi:clipboard-text-search-outline", TELEKOM_STATUS_URL),
    "open_contracts": ("mdi:card-account-details-outline", TELEKOM_CONTRACTS_URL),
    "open_bills": ("mdi:receipt-text-outline", TELEKOM_BILLING_URL),
}

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([TelekomLinkButton(entry, key, icon, url)
                        for key, (icon, url) in ACTIONS.items()])

class TelekomLinkButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry, key, icon, url):
        self._key = key
        self._url = url
        self._attr_icon = icon
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_fixedline_{key}"
        self._attr_device_info = device_info(entry)

    async def async_press(self):
        # This is local UI feedback only. No account data or request sent to Telekom.
        if self._key == "report_fault":
            explanation = ("Die Telekom prüft deine Leitung. Melde die Störung anschließend auf der offiziellen Webseite. "
                           "Home Assistant hat noch keine Störungsmeldung übermittelt. Bei einem Internetausfall ggf. Mobilfunk verwenden.")
        elif self._key == "fault_status":
            explanation = "Den offiziellen Bearbeitungsstand siehst du nach der Anmeldung auf der Telekom-Webseite."
        else:
            explanation = "Die Daten werden nach deiner Anmeldung auf der Telekom-Webseite angezeigt, nicht in Home Assistant."
        await self.hass.services.async_call(
            "persistent_notification", "create",
            {"title": "MeinMagenta · Telekom",
             "message": f"{explanation}\n\n[Offizielle Telekom-Seite öffnen]({self._url})",
             "notification_id": self._attr_unique_id},
            blocking=True,
        )
