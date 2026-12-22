"""Discover sensors by contract; absent source fields remain unavailable."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfInformation, UnitOfTime
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_SOURCE, DOMAIN, SOURCE_FIXEDLINE, FIXEDLINE_NUMERIC_FIELDS
from .fixedline import FixedlineNumericSensor

GIB = UnitOfInformation.GIBIBYTES
_FIELDS = (
    SensorEntityDescription(key="kind", translation_key="kind", icon="mdi:card-account-details-outline"),
    SensorEntityDescription(key="tariff", translation_key="tariff", icon="mdi:cellphone"),
    SensorEntityDescription(key="monthly_price_eur", translation_key="monthly_price_eur", device_class=SensorDeviceClass.MONETARY, native_unit_of_measurement="EUR"),
    SensorEntityDescription(key="contract_end", translation_key="contract_end", device_class=SensorDeviceClass.DATE),
    SensorEntityDescription(key="cancellation_deadline", translation_key="cancellation_deadline", device_class=SensorDeviceClass.DATE),
    SensorEntityDescription(key="invoice_amount_eur", translation_key="invoice_amount_eur", device_class=SensorDeviceClass.MONETARY, native_unit_of_measurement="EUR"),
    SensorEntityDescription(key="invoice_date", translation_key="invoice_date", device_class=SensorDeviceClass.DATE),
    SensorEntityDescription(key="invoice_status", translation_key="invoice_status", icon="mdi:receipt-text-check"),
    SensorEntityDescription(key="outstanding_eur", translation_key="outstanding_eur", device_class=SensorDeviceClass.MONETARY, native_unit_of_measurement="EUR"),
    SensorEntityDescription(key="total_gb", translation_key="total_gb", device_class=SensorDeviceClass.DATA_SIZE, native_unit_of_measurement=GIB, state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="remaining_gb", translation_key="remaining_gb", device_class=SensorDeviceClass.DATA_SIZE, native_unit_of_measurement=GIB, state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="used_gb", translation_key="used_gb", device_class=SensorDeviceClass.DATA_SIZE, native_unit_of_measurement=GIB, state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="remaining_percent", translation_key="remaining_percent", native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT, icon="mdi:chart-donut"),
    SensorEntityDescription(key="remaining_seconds", translation_key="remaining_seconds", device_class=SensorDeviceClass.DURATION, native_unit_of_measurement=UnitOfTime.SECONDS),
    SensorEntityDescription(key="available_gifts", translation_key="available_gifts", icon="mdi:gift-outline"),
    SensorEntityDescription(key="available_gift_gb", translation_key="available_gift_gb", device_class=SensorDeviceClass.DATA_SIZE, native_unit_of_measurement=GIB),
)


async def async_setup_entry(hass, entry, async_add_entities):
    if entry.data[CONF_SOURCE] == SOURCE_FIXEDLINE:
        async_add_entities([FixedlineNumericSensor(entry, key, entry.data[key])
                            for key in FIXEDLINE_NUMERIC_FIELDS if entry.data.get(key)])
        return
    coordinator = entry.runtime_data
    known = set()

    def discover():
        if coordinator.data is None:
            return
        new = []
        for contract in coordinator.data.contracts:
            for description in _FIELDS:
                identity = (contract.id, description.key)
                if identity in known or getattr(contract, description.key) is None:
                    continue
                known.add(identity)
                new.append(ContractSensor(coordinator, entry, contract, description))
        if new:
            async_add_entities(new)

    discover()
    entry.async_on_unload(coordinator.async_add_listener(discover))
    async_add_entities([UpdatedSensor(coordinator, entry)])


class ContractSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, contract, description):
        super().__init__(coordinator)
        self.contract_id = contract.id
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{contract.id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry.entry_id}_{contract.id}")},
            name=contract.label, manufacturer="Telekom (unofficial)",
            model="MeinMagenta account contract",
        )

    @property
    def _contract(self):
        return next((c for c in self.coordinator.data.contracts if c.id == self.contract_id), None)

    @property
    def available(self):
        return super().available and self._contract is not None and self.native_value is not None

    @property
    def native_value(self):
        contract = self._contract
        value = getattr(contract, self.entity_description.key) if contract else None
        if self.entity_description.key.endswith("_gb") and isinstance(value, (int, float)):
            return round(value, 3)
        return value


class UpdatedSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "last_refresh"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:update"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_last_refresh"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title,
                                           manufacturer="Telekom (unofficial)", model="Data source")

    @property
    def native_value(self):
        return self.coordinator.data.fetched_at

    @property
    def extra_state_attributes(self):
        return {"source_updated_at": self.coordinator.data.source_updated_at.isoformat()
                if self.coordinator.data.source_updated_at else None}
