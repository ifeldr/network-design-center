from django.urls import reverse
from netbox.plugins import PluginTemplateExtension

from .data import device_payload
from .i18n import js_strings
from .settings import user_prefs


class DeviceFace(PluginTemplateExtension):
    models = ['dcim.device']

    def right_page(self):
        user = self.context['request'].user
        prefs = user_prefs(user)
        if not prefs['device_panel']:
            return ''
        device = self.context['object']
        item = device_payload(device, user)
        if not item or not (item.get('rj') or item.get('sfp') or item.get('fp') or item.get('rp') or device.position):
            return ''
        return self.render('netbox_rk/inc/device_panel.html', extra_context={
            'ndc': {'item': item, 'mode': 'device', 'uh': 40, 'prefs': prefs,
                    'save': reverse('plugins:netbox_rk:preferences')},
            'ndc_i18n': js_strings(),
        })


template_extensions = [DeviceFace]
