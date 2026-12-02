"""Prova dentro NetBox (dopo tools/seed_demo.py):
python manage.py shell -c "exec(open('tests/netbox_smoke.py').read())"
"""
import json
import re
from django.test import Client
from django.contrib.auth import get_user_model
from dcim.models import Device, Rack, Site
from netbox_rk.data import rack_payload

fails = []


def check(name, ok, info=''):
    print(('✓ ' if ok else '✗ ') + name + ('' if ok else f'  [{info}]'))
    if not ok:
        fails.append(name)


r = Rack.objects.get(name='BA.FA0')
p = rack_payload(r)
kinds = {i['n']: i['k'] for i in p['items']}
check('disegni riconosciuti', kinds['BA.FA0 SW01'] == 'sw' and kinds['BA.FA0 pannello B'] == 'patch'
      and kinds['BA.FA0 cassetto A'] == 'fo' and kinds['BA.FA0 cieco 29'] == 'blank' and kinds['BA.FA0 UPS01'] == 'ups'
      and kinds['BA.FA0 PDU01'] == 'vde' and kinds['BA.FA0 FW01'] == 'fw', kinds)
sw = next(i for i in p['items'] if i['n'] == 'BA.FA0 SW01')
check('porte e collegamenti dello switch', len(sw['rj']) == 48 and len(sw['sfp']) == 4 and sw['poe'] == 1
      and sw['rj'][0]['on'] == 1 and sw['rj'][0]['p'] == 'BA.FA0 pannello B · 1' and sw['rj'][0]['c'] == '#2196f3', sw['rj'][0])
check('porte in ordine naturale', [x['n'] for x in sw['rj'][:11]] == [str(i) for i in range(1, 12)])
check('prenotazione e profondità', p['res'][0]['units'] == [23.0, 24.0, 25.0, 26.0] and p['depth'] == 800)
check('marca dal produttore', sw.get('v') == 'hpe' and next(i for i in p['items'] if i['n'] == 'BA.FA0 RT01')['v'] == 'mikrotik')

srv = next(i for i in p['items'] if i['n'] == 'BA.FA0 SRV01')
check('immagini dei tipi di dispositivo nei dati', srv.get('fi', '').endswith('.png') and srv.get('ri', '').endswith('.png'), srv.get('fi'))

c = Client()
c.force_login(get_user_model().objects.get(username='admin'))
for url, what in [(f'/dcim/racks/{r.pk}/rk/', 'ndc-data'), (f'/dcim/sites/{Site.objects.first().pk}/rk/', 'ndc-data'),
                  (f'/dcim/devices/{Device.objects.get(name="BA.FA0 SW01").pk}/', 'ndc-dev-data')]:
    resp = c.get(url)
    html = resp.content.decode()
    m = re.search(r'<script id="' + what + r'" type="application/json">(.*?)</script>', html, re.S)
    check(f'pagina {url}', resp.status_code == 200 and m and json.loads(m.group(1)) and 'netbox_rk/rk.js' in html, resp.status_code)
check('immagine servita da NetBox', c.get(srv['fi']).status_code == 200, srv['fi'])
data = json.loads(re.search(r'<script id="ndc-data" type="application/json">(.*?)</script>', c.get(f'/dcim/racks/{r.pk}/rk/').content.decode(), re.S).group(1))
check('grafica predefinita passata alla pagina', data.get('style') == 'ndc', data.get('style'))
resp = c.get(f'/dcim/racks/{r.pk}/')
check('scheda «Rack view» nella pagina dell\'armadio', f'/dcim/racks/{r.pk}/rk/' in resp.content.decode())

# un utente senza permessi non vede gli apparati
u = get_user_model().objects.get_or_create(username='nessuno')[0]
check('permessi rispettati', len(rack_payload(r, u)['items']) == 0)
print(f'{"FALLITO" if fails else "OK"}: {len(fails)} errori')
if fails:
    raise SystemExit(1)
