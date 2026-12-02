import re

from django import forms
from django.utils.translation import gettext, gettext_lazy as _

from .kinds import KINDS
from .models import STYLE_CHOICES, Settings


def _parse(text, value_ok, field):
    """Righe «chiave = valore» → dizionario, con errore sulla riga sbagliata."""
    out = {}
    for n, line in enumerate((text or '').splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        m = re.match(r'^(.+?)\s*[=:]\s*(.+)$', line)
        if not m or not value_ok(m.group(2).strip()):
            raise forms.ValidationError(_('Line %(n)s is not valid: %(line)s'), params={'n': n, 'line': line}, code=field)
        out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


class SettingsForm(forms.ModelForm):
    style = forms.ChoiceField(label=_('Graphics'), choices=(('', _('Configuration file default')), *STYLE_CHOICES), required=False,
                              help_text=_('Default for every user; each user can choose another one in their preferences or in the view'))
    unit_height = forms.IntegerField(label=_('Rack unit height (px)'), min_value=14, max_value=44, required=False)
    device_panel = forms.TypedChoiceField(
        label=_('Front panel on device pages'), required=False,
        choices=(('', _('Configuration file default')), ('true', _('Shown')), ('false', _('Hidden'))),
        coerce=lambda v: {'true': True, 'false': False}.get(v), empty_value=None)
    role_kinds_text = forms.CharField(
        label=_('Drawings by role or model'), required=False, widget=forms.Textarea(attrs={'rows': 6, 'class': 'font-monospace'}),
    )
    depths_text = forms.CharField(
        label=_('Depths by drawing (mm)'), required=False, widget=forms.Textarea(attrs={'rows': 4, 'class': 'font-monospace'}),
        help_text=_('One per line, for the 3D view: drawing = millimetres, e.g. srv = 700'))

    class Meta:
        model = Settings
        fields = ('style', 'unit_height', 'device_panel')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role_kinds_text'].help_text = gettext(
            'One per line: role slug, role name or device type model = drawing. Drawings: %(k)s') % {'k': ', '.join(KINDS)}
        inst = self.instance
        self.initial['device_panel'] = '' if inst.device_panel is None else ('true' if inst.device_panel else 'false')
        self.initial['role_kinds_text'] = '\n'.join(f'{k} = {v}' for k, v in (inst.role_kinds or {}).items())
        self.initial['depths_text'] = '\n'.join(f'{k} = {v}' for k, v in (inst.depths or {}).items())

    def clean_role_kinds_text(self):
        return _parse(self.cleaned_data['role_kinds_text'], lambda v: v in KINDS, 'role_kinds')

    def clean_depths_text(self):
        d = _parse(self.cleaned_data['depths_text'], lambda v: v.isdigit() and 5 <= int(v) <= 1500, 'depths')
        bad = [k for k in d if k not in KINDS]
        if bad:
            raise forms.ValidationError(_('Unknown drawing: %(k)s'), params={'k': ', '.join(bad)})
        return {k: int(v) for k, v in d.items()}

    def save(self, commit=True):
        self.instance.role_kinds = self.cleaned_data['role_kinds_text']
        self.instance.depths = self.cleaned_data['depths_text']
        self.instance.device_panel = self.cleaned_data['device_panel']
        return super().save(commit)
