"""Classificazione degli apparati NetBox nei tipi grafici del Network Design Center.

Questo modulo non importa Django: le funzioni lavorano su stringhe e numeri e si
possono provare senza un'istanza di NetBox.
"""
import re

# tipi grafici disegnati da rk.js
KINDS = ('patch', 'fo', 'cm', 'blank', 'shelf', 'sw', 'fw', 'router', 'hub', 'srv', 'ups', 'vde', 'unel', 'gen')

# profondità tipica in millimetri, usata nella vista 3D quando NetBox non la conosce
DEPTHS = {
    'patch': 120, 'fo': 250, 'cm': 80, 'blank': 15, 'shelf': 400, 'sw': 260, 'fw': 300, 'router': 280,
    'hub': 200, 'srv': 650, 'ups': 450, 'vde': 60, 'unel': 60, 'gen': 300,
}

# marche riconosciute: chiave → (logo, colore del logo o None)
VENDORS = {
    'ubiquiti': ('UniFi', None), 'mikrotik': ('MikroTik', None), 'hpe': ('HPE', None), 'aruba': ('aruba', None),
    'cisco': ('cisco', None), 'zte': ('ZTE', None), 'ruckus': ('RUCKUS', None), 'synology': ('Synology', None),
    'dell': ('DELL', None), 'qnap': ('QNAP', '#5aa9ff'), 'hikvision': ('HIKVISION', '#ff4d4d'),
    'apc': ('APC', '#3dcd58'), 'eaton': ('EATON', '#4da3ff'), 'fortinet': ('FORTINET', '#ff5a4d'),
    'sophos': ('SOPHOS', '#6ea8fe'), 'watchguard': ('WatchGuard', '#ff5a6e'), 'paloalto': ('paloalto', '#fa582d'),
    'lenovo': ('Lenovo', '#ff5a52'), 'supermicro': ('SUPERMICRO', '#3ddc84'), 'fujitsu': ('FUJITSU', '#ff4d5e'),
    'tplink': ('tp-link', '#36c6d6'), 'netgear': ('NETGEAR', '#b07ee8'), 'zyxel': ('ZYXEL', '#4da3ff'),
    'dlink': ('D-Link', '#36c6d6'), 'juniper': ('JUNIPER', '#8fd14f'), 'extreme': ('EXTREME', '#b884ef'),
    'panduit': ('PANDUIT', None), 'commscope': ('CommScope', None), 'legrand': ('legrand', None),
    'schneider': ('Schneider', None), 'powertronix': ('POWERTRONIX', '#ff4d4d'),
}
VENDOR_ALIASES = [
    (r'ubiquiti|unifi|ubnt', 'ubiquiti'), (r'mikrotik|routerboard', 'mikrotik'), (r'aruba', 'aruba'),
    (r'\bhpe?\b|hewlett|procurve', 'hpe'), (r'cisco|meraki', 'cisco'), (r'\bzte\b', 'zte'), (r'ruckus', 'ruckus'),
    (r'synology', 'synology'), (r'\bdell\b', 'dell'), (r'qnap', 'qnap'), (r'hikvision', 'hikvision'),
    (r'\bapc\b', 'apc'), (r'eaton', 'eaton'), (r'fortinet|fortigate', 'fortinet'), (r'sophos', 'sophos'),
    (r'watchguard', 'watchguard'), (r'palo ?alto', 'paloalto'), (r'lenovo', 'lenovo'), (r'supermicro', 'supermicro'),
    (r'fujitsu', 'fujitsu'), (r'tp-?link|omada', 'tplink'), (r'netgear', 'netgear'), (r'zyxel', 'zyxel'),
    (r'd-?link', 'dlink'), (r'juniper|mist', 'juniper'), (r'extreme', 'extreme'), (r'panduit', 'panduit'),
    (r'commscope|systimax', 'commscope'), (r'legrand', 'legrand'), (r'schneider', 'schneider'),
    (r'powertronix', 'powertronix'),
]

ROLE_RULES = [
    (r'cieco|blank|filler', 'blank'),
    (r'passacav|cable ?manag|organi[sz]er', 'cm'),
    (r'fibr|ottic|fiber|fibre|\bodf\b|cassett', 'fo'),
    (r'patch|permutaz|pannell', 'patch'),
    (r'ripian|mensol|shelf|tray', 'shelf'),
    (r'firewall|utm|\bngfw\b', 'fw'),
    (r'router|gateway|\bcpe\b', 'router'),
    (r'switch', 'sw'),
    (r'\bups\b|gruppo di continuit', 'ups'),
    (r'\bpdu\b|multipres|ciabatt|power ?strip|power distribution', 'vde'),
    (r'server|\bnas\b|storage|\bnvr\b|\bdvr\b|hypervisor|\bsan\b|compute', 'srv'),
    (r'media ?conv|converter', 'hub'),
]

FIBER_PORT = re.compile(r'^(lc|sc|st|fc|mpo|mtrj|mt-rj|lsh|cs|sn|urm|e2000|splice)', re.I)
COPPER_IFACE = re.compile(r'base-t|base-tx|^other$|^100base-fx-?$', re.I)


def vendor_key(manufacturer):
    """Nome del produttore NetBox → chiave della marca nel simulatore (o None)."""
    s = (manufacturer or '').lower()
    for rx, key in VENDOR_ALIASES:
        if re.search(rx, s):
            return key
    return None


def iface_slot(iface_type):
    """Tipo di interfaccia NetBox → 'rj' (rame), 'sfp' (gabbia ottica) o None (virtuale, wireless…)."""
    t = (iface_type or '').lower()
    if not t or t in ('virtual', 'bridge', 'lag') or t.startswith('ieee802.11') or t.startswith('ieee802.15') \
            or t in ('other-wireless', 'gsm', 'cdma', 'lte', '4g', '5g'):
        return None
    if COPPER_IFACE.search(t):
        return 'rj'
    return 'sfp'


def is_fiber_port(port_type):
    return bool(FIBER_PORT.match(port_type or ''))


def detect_kind(role='', model='', role_slug='', manufacturer='', n_ifaces=0, n_front=0, front_fiber=0, n_outlets=0,
                outlet_types=(), u_height=1, overrides=None):
    """Sceglie il disegno dell'apparato.

    Ordine: corrispondenza nella configurazione (ruolo), parole del ruolo e del modello, poi i componenti.
    """
    overrides = overrides or {}
    for key in (role_slug, role, model):
        k = overrides.get((key or '').lower())
        if k in KINDS:
            return k
    text = f'{role} {model}'.lower()
    for rx, kind in ROLE_RULES:
        if re.search(rx, text):
            if kind in ('patch', 'fo') and n_front:
                return 'fo' if front_fiber * 2 > n_front else 'patch'
            if kind == 'vde' and unel_outlets(outlet_types):
                return 'unel'
            return kind
    if n_front and not n_ifaces:
        return 'fo' if front_fiber * 2 > n_front else 'patch'
    if n_outlets >= 4 and n_ifaces <= 2:
        return 'unel' if unel_outlets(outlet_types) else 'vde'
    if n_ifaces >= 8 and u_height <= 2:
        return 'sw'
    if u_height >= 2 and n_ifaces <= 8:
        return 'srv'
    return 'gen'


def unel_outlets(types):
    """Prese di tipo domestico (Schuko, italiane): multipresa «Unel» invece di PDU IEC."""
    types = [t or '' for t in types]
    return bool(types) and sum(1 for t in types if re.match(r'(cee-7|ita-|nema-5|bs-1363|type-[a-z])', t)) * 2 > len(types)


def rack_depth_mm(outer_depth=None, mounting_depth=None, outer_unit=None, u_height=42):
    """Profondità utile dell'armadio in mm: profondità di montaggio, altrimenti quella esterna (anche in pollici)."""
    if mounting_depth:
        return int(mounting_depth)
    if outer_depth:
        mm = float(outer_depth) * (25.4 if (outer_unit or '').lower().startswith('in') else 1)
        return max(200, int(mm) - 100)
    return 450 if u_height <= 15 else 800
