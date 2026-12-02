"""Dati di NetBox → struttura JSON letta da rk.js.

Le query sono raggruppate (una per tipo di componente, una per i cavi) per non fare una
query per porta anche negli armadi con centinaia di porte.
"""
from collections import defaultdict

from django.contrib.contenttypes.models import ContentType
from django.urls import reverse

from dcim.models import (
    Cable, CableTermination, Device, FrontPort, Interface, PowerOutlet, Rack, RackReservation, RearPort,
)
from . import kinds as K
from .settings import site_settings


def _url(name):
    """URL di dettaglio con segnaposto per l'id, calcolato una volta sola."""
    return reverse(name, kwargs={'pk': 987654321}).replace('987654321', '{}')


def _num(v):
    return float(v) if v is not None else None


class _Peers:
    """Per ogni porta cablata: colore, etichetta e stato del cavo, nome dell'estremità opposta."""

    def __init__(self, cable_ids, with_names=True):
        self.cables = {c['id']: c for c in Cable.objects.filter(pk__in=cable_ids).values('id', 'color', 'label', 'status')}
        self.ends = defaultdict(list)          # (cavo, lato) → [(tipo, id)]
        self.side = {}                         # (tipo, id) → (cavo, lato)
        for t in CableTermination.objects.filter(cable_id__in=cable_ids).values(
                'cable_id', 'cable_end', 'termination_type_id', 'termination_id'):
            key = (t['termination_type_id'], t['termination_id'])
            self.ends[(t['cable_id'], t['cable_end'])].append(key)
            self.side[key] = (t['cable_id'], t['cable_end'])
        self.names = {}
        if with_names:
            by_type = defaultdict(set)
            for v in self.ends.values():
                for ct, pk in v:
                    by_type[ct].add(pk)
            for ct, pks in by_type.items():
                model = ContentType.objects.get_for_id(ct).model_class()
                if model is None:
                    continue
                qs = model.objects.filter(pk__in=pks)
                has_dev = any(f.name == 'device' for f in model._meta.get_fields())
                if has_dev:
                    qs = qs.select_related('device')
                for o in qs:
                    dev = getattr(o, 'device', None) if has_dev else None
                    label = f'{dev} · {o.name}' if dev is not None and hasattr(o, 'name') else str(o)
                    try:
                        url = o.get_absolute_url()
                    except Exception:
                        url = ''
                    self.names[(ct, pk_of(o))] = (label, url, getattr(dev, 'pk', None))

    def port(self, ct, pk, cable_id):
        """Campi aggiuntivi della porta collegata."""
        c = self.cables.get(cable_id) or {}
        out = {'on': 1}
        if c.get('color'):
            out['c'] = '#' + c['color']
        if c.get('label'):
            out['cl'] = c['label']
        if c.get('status') == 'planned':
            out['pl'] = 1
        s = self.side.get((ct, pk))
        if s:
            far = 'B' if s[1] == 'A' else 'A'
            peers = [self.names[k] for k in self.ends.get((s[0], far), []) if k in self.names]
            if peers:
                out['p'] = ', '.join(p[0] for p in peers)[:160]
                if peers[0][1]:
                    out['pu'] = peers[0][1]
                if peers[0][2]:
                    out['pd'] = peers[0][2]
        return out


def pk_of(o):
    return o.pk


def devices_payload(devices, user=None, peers=True, overrides=None, settings=None):
    """Elenco di apparati con il disegno, le porte e i collegamenti."""
    devices = list(devices)
    if not devices:
        return []
    ids = [d.pk for d in devices]
    st = settings or site_settings()
    overrides = {k.lower(): v for k, v in (overrides if overrides is not None else (st['role_kinds'] or {})).items()}
    depths = {**K.DEPTHS, **{k: int(v) for k, v in (st['depths'] or {}).items()}}

    def comp(model, fields):
        qs = model.objects.filter(device_id__in=ids)
        if user is not None:
            qs = qs.restrict(user, 'view')
        rows = defaultdict(list)
        for r in qs.values('id', 'device_id', 'name', 'cable_id', 'mark_connected', *fields):
            rows[r['device_id']].append(r)
        return rows

    ifaces = comp(Interface, ('type', 'poe_mode', 'description', 'enabled', 'mgmt_only'))
    fronts = comp(FrontPort, ('type', 'color', 'description'))
    rears = comp(RearPort, ('type', 'color', 'description'))
    outlets = comp(PowerOutlet, ('type',))

    cts = {m: ContentType.objects.get_for_model(m).pk for m in (Interface, FrontPort, RearPort)}
    urls = {Interface: _url('dcim:interface'), FrontPort: _url('dcim:frontport'), RearPort: _url('dcim:rearport')}
    cable_ids = {r['cable_id'] for src in (ifaces, fronts, rears) for v in src.values() for r in v if r['cable_id']}
    P = _Peers(cable_ids, with_names=peers) if cable_ids else None

    def port(model, r, color=None):
        o = {'n': r['name'], 'u': urls[model].format(r['id'])}
        if r.get('description'):
            o['d'] = r['description'][:120]
        if color:
            o['k'] = '#' + color
        if r['cable_id'] and P:
            o.update(P.port(cts[model], r['id'], r['cable_id']))
        elif r['mark_connected']:
            o['on'] = 1
        if r.get('enabled') is False:
            o['off'] = 1
        return o

    out = []
    for d in devices:
        dt = d.device_type
        man = dt.manufacturer.name if dt and dt.manufacturer else ''
        role = d.role.name if d.role else ''
        il = ifaces.get(d.pk, [])
        rj, sfp = [], []
        for r in il:
            slot = K.iface_slot(r['type'])
            if slot == 'rj':
                rj.append(port(Interface, r))
            elif slot == 'sfp':
                sfp.append(port(Interface, r))
        fl, rl, ol = fronts.get(d.pk, []), rears.get(d.pk, []), outlets.get(d.pk, [])
        fiber = sum(1 for r in fl if K.is_fiber_port(r['type']))
        h = float(dt.u_height) if dt else 1.0
        kind = K.detect_kind(
            role=role, model=dt.model if dt else '', manufacturer=man, n_ifaces=len(rj) + len(sfp),
            n_front=len(fl), front_fiber=fiber, n_outlets=len(ol), outlet_types=[r['type'] for r in ol],
            u_height=h, overrides=overrides, role_slug=d.role.slug if d.role else '',
        )
        vk = K.vendor_key(man)
        item = {
            'id': d.pk, 'n': d.name or str(d), 'u': d.get_absolute_url(), 'k': kind,
            'pos': _num(d.position), 'h': h, 'face': d.face or 'front', 'fd': bool(dt and dt.is_full_depth),
            'm': dt.model if dt else '', 'mf': man, 'r': role, 'rc': ('#' + d.role.color) if d.role and d.role.color else '',
            'st': d.get_status_display(), 'sv': d.status,
            'dep': depths.get(kind, 300),
        }
        for key, field in (('fi', 'front_image'), ('ri', 'rear_image')):
            img = getattr(dt, field, None) if dt else None
            if img:
                try:
                    item[key] = img.url
                except ValueError:
                    pass
        if vk:
            item['v'] = vk
            item['vl'], vc = K.VENDORS[vk]
            if vc:
                item['vc'] = vc
        if rj:
            item['rj'] = rj
        if sfp:
            item['sfp'] = sfp
        if any((r.get('poe_mode') or '') == 'pse' for r in il):
            item['poe'] = 1
        if fl:
            item['fp'] = [port(FrontPort, r, r.get('color')) for r in fl]
            item['fpf'] = fiber
        if rl:
            item['rp'] = [port(RearPort, r, r.get('color')) for r in rl]
        if ol:
            c19 = sum(1 for r in ol if 'c19' in (r['type'] or ''))
            item['po'] = {'n': len(ol), 'c19': c19, 'c13': len(ol) - c19}
        if d.serial:
            item['sn'] = d.serial
        if d.asset_tag:
            item['at'] = d.asset_tag
        if d.primary_ip:
            item['ip'] = str(d.primary_ip.address.ip)
        out.append(item)
    return out


def rack_payload(rack, user=None, peers=True, settings=None):
    devs = Device.objects.filter(rack=rack).select_related(
        'device_type__manufacturer', 'role', 'primary_ip4', 'primary_ip6')
    if user is not None:
        devs = devs.restrict(user, 'view')
    devs = list(devs)
    mounted = [d for d in devs if d.position is not None and d.device_type and d.device_type.u_height > 0]
    zero = [d for d in devs if d not in mounted]
    res = RackReservation.objects.filter(rack=rack)
    if user is not None:
        res = res.restrict(user, 'view')
    units = int(rack.u_height)
    return {
        'id': rack.pk, 'n': rack.name, 'u': rack.get_absolute_url(),
        'tab': reverse('dcim:rack_rk', kwargs={'pk': rack.pk}),
        'units': units, 'start': int(rack.starting_unit or 1), 'desc': bool(rack.desc_units),
        'depth': K.rack_depth_mm(rack.outer_depth, rack.mounting_depth, rack.outer_unit, units),
        'site': str(rack.site) if rack.site_id else '', 'loc': str(rack.location) if rack.location_id else '',
        'st': rack.get_status_display(), 'role': str(rack.role) if rack.role_id else '',
        'facility': rack.facility_id or '',
        'items': devices_payload(mounted, user, peers=peers, settings=settings),
        'zero': [{'n': d.name or str(d), 'u': d.get_absolute_url(), 'r': d.role.name if d.role else ''} for d in zero],
        'res': [{'units': [float(u) for u in r.units], 'd': r.description or '', 'by': str(r.user) if r.user_id else ''}
                for r in res],
    }


def racks_payload(racks, user=None):
    """Sala: più armadi, senza i nomi dei collegamenti (meno query)."""
    st = site_settings()
    return [rack_payload(r, user, peers=False, settings=st) for r in racks]


def device_payload(device, user=None):
    data = devices_payload([device], user)
    return data[0] if data else None
