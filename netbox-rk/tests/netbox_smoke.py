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
check('grafica predefinita passata alla pagina', data['prefs']['style'] == 'ndc', data.get('prefs'))
resp = c.get(f'/dcim/racks/{r.pk}/')
check('scheda «Rack view» nella pagina dell\'armadio', f'/dcim/racks/{r.pk}/rk/' in resp.content.decode())

# impostazioni dalla pagina web del plugin e preferenze dell'utente
from netbox_rk.models import Settings
from netbox_rk.settings import user_prefs
Settings.objects.all().delete()
admin = get_user_model().objects.get(username='admin')
for k in list((admin.config.get('plugins.netbox_rk') or {})):
    admin.config.clear(f'plugins.netbox_rk.{k}')
check('pagina delle impostazioni', c.get('/plugins/rk/settings/').status_code == 200)
resp = c.post('/plugins/rk/settings/', {'style': 'netbox', 'unit_height': '30', 'device_panel': 'true',
                                        'role_kinds_text': 'switch = hub', 'depths_text': 'srv = 720'})
st = Settings.objects.get(pk=1)
check('impostazioni salvate', resp.status_code == 302 and st.style == 'netbox' and st.unit_height == 30
      and st.role_kinds == {'switch': 'hub'} and st.depths == {'srv': 720}, resp.status_code)
p2 = rack_payload(r)
check('impostazioni applicate ai disegni', next(i for i in p2['items'] if i['n'] == 'BA.FA0 SW01')['k'] == 'hub'
      and next(i for i in p2['items'] if i['n'] == 'BA.FA0 SRV01')['dep'] == 720)
check('grafica predefinita per tutti', user_prefs(admin)['style'] == 'netbox' and user_prefs(admin)['uh'] == 30)
bad = c.post('/plugins/rk/settings/', {'style': 'ndc', 'role_kinds_text': 'switch = boh', 'depths_text': ''})
check('riga non valida rifiutata', bad.status_code == 200 and Settings.objects.get(pk=1).style == 'netbox')
resp = c.post('/plugins/rk/preferences/', data=json.dumps({'style': 'mixed', 'uh': 22, 'labels': False}), content_type='application/json')
admin.refresh_from_db()
check('preferenza salvata dalla vista', resp.status_code == 200 and user_prefs(admin)['style'] == 'mixed'
      and user_prefs(admin)['uh'] == 22 and user_prefs(admin)['labels'] is False, resp.content[:200])
html = c.get('/user/preferences/').content.decode()
check('preferenze del plugin nella pagina Preferenze di NetBox', 'plugins.netbox_rk.style' in html)
data = json.loads(re.search(r'<script id="ndc-data" type="application/json">(.*?)</script>', c.get(f'/dcim/racks/{r.pk}/rk/').content.decode(), re.S).group(1))
check('preferenze passate alla vista', data['prefs']['style'] == 'mixed' and data['save'] == '/plugins/rk/preferences/', data.get('prefs'))
Settings.objects.all().delete()
for k in list((admin.config.get('plugins.netbox_rk') or {})):
    admin.config.clear(f'plugins.netbox_rk.{k}')

# un utente senza permessi non vede gli apparati
u = get_user_model().objects.get_or_create(username='nessuno')[0]
check('permessi rispettati', len(rack_payload(r, u)['items']) == 0)
c2 = Client(); c2.force_login(u)
check('impostazioni vietate senza permesso', c2.get('/plugins/rk/settings/').status_code == 403)
print(f'{"FALLITO" if fails else "OK"}: {len(fails)} errori')
if fails:
    raise SystemExit(1)
