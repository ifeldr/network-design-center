"""Dati dimostrativi per provare il plugin: python manage.py nbshell < seed_demo.py"""
from django.contrib.auth import get_user_model
from dcim.models import (
    Cable, Device, DeviceRole, DeviceType, FrontPort, Interface, InterfaceTemplate, Location, Manufacturer,
    PowerOutlet, Rack, RackReservation, RearPort, Site,
)
from ipam.models import IPAddress

U = get_user_model()
admin = U.objects.filter(username='admin').first() or U.objects.create_superuser('admin', 'admin@example.com', 'admin')

site, _ = Site.objects.get_or_create(name='Sede di Mestre', slug='sede-mestre')
bld, _ = Location.objects.get_or_create(site=site, name='Edificio A', slug='edificio-a')
loc, _ = Location.objects.get_or_create(site=site, parent=bld, name='Piano terra', slug='piano-terra')
loc2, _ = Location.objects.get_or_create(site=site, parent=bld, name='Primo piano', slug='primo-piano')


def role(name, color):
    return DeviceRole.objects.get_or_create(name=name, slug=name.lower().replace(' ', '-'), defaults={'color': color})[0]


R = {k: role(k, c) for k, c in [('Patch panel', '9e9e9e'), ('Cassetto ottico', 'ff9800'), ('Switch', '2196f3'),
                                   ('Firewall', 'f44336'), ('Router', '673ab7'), ('Server', '4caf50'), ('UPS', '795548'),
                                   ('PDU', '607d8b'), ('Passacavi', '424242'), ('Pannello cieco', '616161')]}


def man(n):
    return Manufacturer.objects.get_or_create(name=n, slug=n.lower().replace(' ', '-'))[0]


def dtype(m, model, h=1, full=False, ifaces=()):
    dt, new = DeviceType.objects.get_or_create(manufacturer=man(m), model=model, slug=f'{m}-{model}'.lower().replace(' ', '-').replace('+', 'p'),
                                               defaults={'u_height': h, 'is_full_depth': full})
    if new:
        for name, t, poe in ifaces:
            InterfaceTemplate.objects.create(device_type=dt, name=name, type=t, **({'poe_mode': 'pse'} if poe else {}))
    return dt


sw48 = dtype('HPE', 'Aruba 2930F 48G PoE+ 4SFP+', ifaces=[(str(i), '1000base-t', True) for i in range(1, 49)] + [(str(i), '10gbase-x-sfpp', False) for i in range(49, 53)])
crs = dtype('MikroTik', 'CRS326-24G-2S+RM', ifaces=[(f'ether{i}', '1000base-t', False) for i in range(1, 25)] + [(f'sfp-sfpplus{i}', '10gbase-x-sfpp', False) for i in range(1, 3)])
ccr = dtype('MikroTik', 'CCR2004-16G-2S+', ifaces=[(f'ether{i}', '1000base-t', False) for i in range(1, 17)] + [(f'sfp-sfpplus{i}', '10gbase-x-sfpp', False) for i in range(1, 3)])
fw = dtype('Fortinet', 'FortiGate 100F', ifaces=[(f'port{i}', '1000base-t', False) for i in range(1, 17)] + [(f'x{i}', '10gbase-x-sfpp', False) for i in range(1, 3)])
usw = dtype('Ubiquiti', 'USW-Pro-24-PoE', ifaces=[(f'Port {i}', '1000base-t', True) for i in range(1, 25)] + [(f'SFP+ {i}', '10gbase-x-sfpp', False) for i in range(1, 3)])
nas = dtype('Synology', 'RS1221+', h=2, full=True, ifaces=[(f'LAN {i}', '1000base-t', False) for i in range(1, 5)])
srv = dtype('Dell', 'PowerEdge R650', h=1, full=True, ifaces=[(f'eno{i}', '1000base-t', False) for i in range(1, 3)] + [(f'ens{i}', '25gbase-x-sfp28', False) for i in range(1, 3)])
ups = dtype('APC', 'Smart-UPS SRT 3000 RM', h=2, full=True)
pp = dtype('Panduit', 'Cat6A 24 porte', h=1)
pp48 = dtype('Panduit', 'Cat6A 48 porte', h=2)
fo = dtype('Panduit', 'Cassetto ottico 24 LC', h=1)
cm = dtype('Generico', 'Passacavi 1U', h=1)
bl = dtype('Generico', 'Pannello cieco 1U', h=1)
pdu = dtype('APC', 'PDU Basic 1U 16A', h=1)


def rack(name, h, depth, location, facility):
    return Rack.objects.get_or_create(site=site, name=name, defaults={'u_height': h, 'mounting_depth': depth, 'location': location, 'facility_id': facility, 'status': 'active'})[0]


r1 = rack('BA.FA0', 42, 800, loc, 'FA0')
r2 = rack('BA.FB1', 24, 450, loc2, 'FB1')
r3 = rack('BA.FC0', 42, 1000, loc, 'FC0')


def dev(name, dt, r, pos, role, face='front', serial=''):
    d = Device.objects.filter(name=name, site=site).first()
    if d:
        return d
    d = Device(name=name, device_type=dt, role=R[role], site=site, location=r.location, rack=r, position=pos, face=face, serial=serial, status='active')
    d.full_clean(); d.save()
    return d


def ports(d, n, kind='8p8c', color=''):
    if not FrontPort.objects.filter(device=d).exists():
        for i in range(1, n + 1):
            FrontPort.objects.create(device=d, name=str(i), type=kind, color=color)
            RearPort.objects.create(device=d, name=f'R{i}', type=kind, color=color)


# armadio principale
f1 = dev('BA.FA0 cassetto A', fo, r1, 42, 'Cassetto ottico'); ports(f1, 24, 'lc', 'f2c200')
dev('BA.FA0 passacavi 41', cm, r1, 41, 'Passacavi')
pA = dev('BA.FA0 pannello B', pp48, r1, 39, 'Patch panel'); ports(pA, 48)
dev('BA.FA0 passacavi 38', cm, r1, 38, 'Passacavi')
s1 = dev('BA.FA0 SW01', sw48, r1, 37, 'Switch', serial='SG23F0412')
dev('BA.FA0 passacavi 36', cm, r1, 36, 'Passacavi')
pC = dev('BA.FA0 pannello C', pp, r1, 35, 'Patch panel'); ports(pC, 24)
s2 = dev('BA.FA0 SW02', usw, r1, 34, 'Switch', serial='USW24-7781')
dev('BA.FA0 passacavi 33', cm, r1, 33, 'Passacavi')
rt = dev('BA.FA0 RT01', ccr, r1, 31, 'Router', serial='HFG09KP2Q')
fwd = dev('BA.FA0 FW01', fw, r1, 30, 'Firewall', serial='FG100FTK2201')
dev('BA.FA0 cieco 29', bl, r1, 29, 'Pannello cieco')
dev('BA.FA0 NAS01', nas, r1, 20, 'Server', serial='2160RSA021')
dev('BA.FA0 SRV01', srv, r1, 18, 'Server', serial='7XK2LM3')
dev('BA.FA0 UPS01', ups, r1, 2, 'UPS', serial='AS2208301')
pd = dev('BA.FA0 PDU01', pdu, r1, 10, 'PDU', face='rear')
if not PowerOutlet.objects.filter(device=pd).exists():
    for i in range(1, 9):
        PowerOutlet.objects.create(device=pd, name=f'C13-{i}', type='iec-60320-c13')
if not RackReservation.objects.filter(rack=r1).exists():
    RackReservation.objects.create(rack=r1, units=[23, 24, 25, 26], user=admin, description='Nuovo server ERP')

# armadio di piano
pF = dev('BA.FB1 pannello A', pp, r2, 23, 'Patch panel'); ports(pF, 24)
dev('BA.FB1 passacavi 22', cm, r2, 22, 'Passacavi')
s3 = dev('BA.FB1 SW01', crs, r2, 21, 'Switch', serial='HEX0A1B2C')
dev('BA.FB1 cieco 20', bl, r2, 20, 'Pannello cieco')
f2 = dev('BA.FB1 cassetto B', fo, r2, 19, 'Cassetto ottico'); ports(f2, 12, 'lc', 'f2c200')
dev('BA.FB1 UPS01', ups, r2, 1, 'UPS')
Device.objects.get_or_create(name='Access point corridoio', site=site, defaults={'device_type': usw, 'role': R['Switch'], 'location': loc2, 'rack': r2})

# terzo armadio quasi vuoto
dev('BA.FC0 pannello A', pp, r3, 42, 'Patch panel')
dev('BA.FC0 SRV02', srv, r3, 30, 'Server')


def cable(a, b, color='', label=''):
    if a.cable_id or b.cable_id:
        return
    c = Cable(a_terminations=[a], b_terminations=[b], color=color, label=label, status='connected')
    c.save()


colors = {'blu': '2196f3', 'verde': '4caf50', 'giallo': 'ffeb3b', 'rosso': 'f44336'}
fps = list(FrontPort.objects.filter(device=pA))
ifs = list(Interface.objects.filter(device=s1))
for i in range(36):
    cable(fps[i], ifs[i], colors['blu'] if i < 24 else colors['verde'], f'P{i + 1:03d}')
fps = list(FrontPort.objects.filter(device=pC))
ifs = list(Interface.objects.filter(device=s2))
for i in range(14):
    cable(fps[i], ifs[i], colors['giallo'], f'W{i + 1:03d}')
fps = list(FrontPort.objects.filter(device=pF))
ifs = list(Interface.objects.filter(device=s3))
for i in range(18):
    cable(fps[i], ifs[i], colors['blu'])
# dorsali e collegamenti tra apparati
cable(Interface.objects.get(device=s1, name='49'), FrontPort.objects.get(device=f1, name='1'), 'ffeb3b', 'DOR-01')
cable(Interface.objects.get(device=s3, name='sfp-sfpplus1'), FrontPort.objects.get(device=f2, name='1'), 'ffeb3b', 'DOR-01')
cable(Interface.objects.get(device=s1, name='50'), Interface.objects.get(device=s2, name='SFP+ 1'), '', 'UPL-02')
cable(Interface.objects.get(device=rt, name='ether1'), Interface.objects.get(device=fwd, name='port1'), 'f44336', 'WAN')
cable(Interface.objects.get(device=rt, name='ether2'), Interface.objects.get(device=s1, name='48'), 'f44336')
cable(Interface.objects.get(device=fwd, name='port2'), Interface.objects.get(device=s1, name='47'), 'f44336')
for d, ip in [(s1, '10.10.99.2/24'), (s3, '10.10.99.3/24'), (rt, '10.10.99.1/24')]:
    mg = Interface.objects.filter(device=d).first()
    a, _ = IPAddress.objects.get_or_create(address=ip, defaults={'assigned_object': mg})
    d.primary_ip4 = a; d.save()
print('ok', Device.objects.count(), Cable.objects.count())

# immagini di un tipo di dispositivo, per provare la grafica di NetBox
from io import BytesIO
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile


def picture(h, bg, bays):
    im = Image.new('RGB', (960, 88 * h), bg); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 959, 88 * h - 1], outline=(20, 20, 20), width=3)
    for i in range(bays):
        d.rectangle([140 + i * 70, 12, 200 + i * 70, 88 * h - 12], outline=(160, 160, 160), width=2, fill=(30, 30, 30))
    b = BytesIO(); im.save(b, 'PNG'); return ContentFile(b.getvalue())


if not srv.front_image:
    srv.front_image.save('poweredge-r650-front.png', picture(1, (40, 44, 52), 8), save=False)
    srv.rear_image.save('poweredge-r650-rear.png', picture(1, (60, 60, 60), 0), save=False)
    srv.save()
print('immagini ok')
