
"""Solis Cloud integration for Home Assistant."""
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.const import Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN
from .sensor import SolisCloudDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Solis Cloud from a config entry."""
    coordinator = SolisCloudDataUpdateCoordinator(
        hass, async_get_clientsession(hass), entry
    )

    # v1.1.1: pierwsze pobranie danych MUSI byc tutaj, przed uruchomieniem
    # platform. Tylko wtedy ConfigEntryNotReady sprawia, ze HA sam ponawia
    # start (setup_retry), gdy chmura SolisCloud akurat nie odpowiada.
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok
