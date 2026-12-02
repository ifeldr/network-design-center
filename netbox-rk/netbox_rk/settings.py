"""Impostazioni in vigore: preferenza dell'utente → impostazioni web dell'amministratore →
PLUGINS_CONFIG in configuration.py → valori del plugin."""
from django.db.utils import DatabaseError
from netbox.plugins import get_plugin_config

STYLES = ('ndc', 'netbox', 'mixed')
KEY = 'plugins.netbox_rk.'


def cfg(name):
    return get_plugin_config('netbox_rk', name)


def site_settings():
    """Valori predefiniti per tutti: configurazione, poi pagina «Impostazioni» del plugin."""
    out = {k: cfg(k) for k in ('style', 'unit_height', 'device_panel', 'role_kinds', 'depths')}
    try:
        from .models import Settings
        s = Settings.objects.filter(pk=1).first()
    except DatabaseError:       # tabella non ancora creata (migrazioni non eseguite)
        s = None
    if s:
        if s.style in STYLES:
            out['style'] = s.style
        if s.unit_height:
            out['unit_height'] = s.unit_height
        if s.device_panel is not None:
            out['device_panel'] = s.device_panel
        out['role_kinds'] = {**(out['role_kinds'] or {}), **(s.role_kinds or {})}
        out['depths'] = {**(out['depths'] or {}), **(s.depths or {})}
    if out['style'] not in STYLES:
        out['style'] = 'ndc'
    return out


def _int(v, lo, hi):
    try:
        v = int(v)
    except (TypeError, ValueError):
        return None
    return v if lo <= v <= hi else None


def user_prefs(user, base=None):
    """Impostazioni per l'utente: le sue preferenze, dove le ha scelte, sopra quelle predefinite."""
    base = base or site_settings()
    p = {'style': base['style'], 'uh': base['unit_height'] or 26, 'labels': True, 'uhRoom': 14,
         'device_panel': bool(base['device_panel'])}
    conf = getattr(user, 'config', None) if user is not None and user.is_authenticated else None
    if conf is None:
        return p
    g = lambda k: conf.get(KEY + k)
    if g('style') in STYLES:
        p['style'] = g('style')
    p['uh'] = _int(g('unit_height'), 14, 44) or p['uh']
    p['uhRoom'] = _int(g('room_unit_height'), 8, 30) or p['uhRoom']
    if g('labels') in ('on', 'off'):
        p['labels'] = g('labels') == 'on'
    if g('device_panel') in ('on', 'off'):
        p['device_panel'] = g('device_panel') == 'on'
    return p
