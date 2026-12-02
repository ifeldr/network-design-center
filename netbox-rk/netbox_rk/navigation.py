from django.utils.translation import gettext_lazy as _
from netbox.plugins import PluginMenuItem

menu_items = (
    PluginMenuItem(link='plugins:netbox_rk:settings', link_text=_('Settings'), permissions=['netbox_rk.view_settings']),
)
