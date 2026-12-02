from django.utils.translation import gettext as _


def js_strings():
    """Testi usati da rk.js, tradotti nella lingua dell'utente NetBox."""
    keys = {
        'Front': _('Front'), 'Rear': _('Rear'), 'Side': _('Side'), 'Perspective': _('Perspective'), 'Zoom': _('Zoom'),
        'Labels': _('Labels'), 'connected': _('connected'), 'free': _('free'), 'reserved': _('reserved'),
        'Reserved': _('Reserved'), 'Connected': _('Connected'), 'Free': _('Free'), 'Disabled': _('Disabled'),
        'planned': _('planned'), 'Ports': _('Ports'), 'front': _('front'), 'rear': _('rear'),
        'full depth': _('full depth'), 'rear side': _('rear side'), 'rear ports': _('rear ports'),
        'Rear ports': _('Rear ports'), 'shelf': _('shelf'), 'No racks': _('No racks'),
        'Not mounted in units': _('Not mounted in units'), 'ports connected': _('ports connected'),
        'Click a port to open it': _('Click a port to open it'),
        'Graphics': _('Graphics'), 'Mixed': _('Mixed'),
        'My preferences': _('My preferences'), 'Defaults for everyone': _('Defaults for everyone'),
        'NetBox graphics: device type images and role colours': _('NetBox graphics: device type images and role colours'),
        'Device type images where available, otherwise Network Design Center': _('Device type images where available, otherwise Network Design Center'),
        'Drag to rotate · wheel to zoom · devices reaching the back in red':
            _('Drag to rotate · wheel to zoom · devices reaching the back in red'),
    }
    return keys
