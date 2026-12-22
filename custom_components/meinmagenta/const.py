"""Integration constants."""
DOMAIN = "meinmagenta"
CONF_SOURCE = "source"
CONF_LABEL = "label"
CONF_ENDPOINT = "endpoint"
CONF_TOKEN = "token"
CONF_INTERVAL = "interval"
SOURCE_DATAPASS = "datapass"
SOURCE_BRIDGE = "bridge"
DEFAULT_INTERVAL = 15
DATAPASS_URL = "https://pass.telekom.de/home"
LEGACY_URL = "https://pass.telekom.de/api/service/generic/v1/status"
SOURCE_FIXEDLINE = "fixedline"
FIXEDLINE_NUMERIC_FIELDS = (
    "download_rate", "upload_rate", "download_total", "upload_total",
    "optical_rx", "optical_tx", "latency",
)
FIXEDLINE_BINARY_FIELDS = ("connection", "telephony")
TELEKOM_REPORT_URL = "https://www.telekom.de/hilfe/hilfe-bei-stoerungen"
TELEKOM_STATUS_URL = "https://www.telekom.de/hilfe/hilfe-bei-stoerungen/uebersicht-status"
TELEKOM_CONTRACTS_URL = "https://www.telekom.de/mein-magenta-kundencenter/vertraege"
TELEKOM_BILLING_URL = "https://www.telekom.de/mein-magenta-kundencenter/zahlungen"
