"""Preferenze personali, nella sezione «Plugins» della pagina Preferenze dell'utente NetBox."""
from django.utils.translation import gettext_lazy as _
from users.preferences import UserPreference

DEFAULT = ('', _('Default'))

preferences = {
    'style': UserPreference(
        label=_('Rack graphics'),
        choices=(DEFAULT, ('ndc', 'Network Design Center'), ('netbox', 'NetBox'), ('mixed', _('Mixed'))),
        default='',
        description=_('How devices are drawn in the rack view, the rack room and the device front panel'),
    ),
    'unit_height': UserPreference(
        label=_('Rack unit height'),
        choices=(DEFAULT, *((str(v), f'{v} px') for v in (16, 20, 26, 32, 40))),
        default='',
        description=_('Zoom of the rack view'),
    ),
    'labels': UserPreference(
        label=_('Device labels in the rack view'),
        choices=(('on', _('Shown')), ('off', _('Hidden'))),
        default='on',
    ),
    'device_panel': UserPreference(
        label=_('Front panel on device pages'),
        choices=(DEFAULT, ('on', _('Shown')), ('off', _('Hidden'))),
        default='',
    ),
}
