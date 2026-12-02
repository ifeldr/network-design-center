from netbox.plugins import PluginTemplateExtension

from .data import cfg, device_payload
from .i18n import js_strings


class DeviceFace(PluginTemplateExtension):
    models = ['dcim.device']

    def right_page(self):
        if not cfg('device_panel'):
            return ''
        device = self.context['object']
        item = device_payload(device, self.context['request'].user)
        if not item or not (item.get('rj') or item.get('sfp') or item.get('fp') or item.get('rp') or device.position):
            return ''
        return self.render('netbox_rk/inc/device_panel.html', extra_context={'ndc': {'item': item, 'mode': 'device', 'uh': 40, 'style': cfg('style')}, 'ndc_i18n': js_strings()})


template_extensions = [DeviceFace]
