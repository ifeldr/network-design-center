"""Scrive e compila le traduzioni italiane (netbox_rk/locale/it/LC_MESSAGES/django.po/.mo)."""
import os, polib
IT = {
    'Rack view': 'Vista armadio', 'Rack room': 'Sala armadi', 'Loading…': 'Caricamento…', 'Front panel': 'Frontale',
    'Front': 'Fronte', 'Rear': 'Retro', 'Side': 'Laterale', 'Perspective': 'Prospettiva', 'Zoom': 'Zoom',
    'Labels': 'Etichette', 'connected': 'collegata', 'free': 'libera', 'reserved': 'prenotata', 'Reserved': 'Prenotato',
    'Connected': 'Collegata', 'Free': 'Libera', 'Disabled': 'Disattivata', 'planned': 'pianificato', 'Ports': 'Porte',
    'front': 'fronte', 'rear': 'retro', 'full depth': 'profondità piena', 'rear side': 'lato posteriore',
    'rear ports': 'porte posteriori', 'Rear ports': 'Porte posteriori', 'shelf': 'ripiano', 'No racks': 'Nessun armadio',
    'Not mounted in units': 'Non montati nelle unità', 'ports connected': 'porte collegate',
    'Click a port to open it': 'Clic su una porta per aprirla',
    'Graphics': 'Grafica', 'Mixed': 'Mista',
    'NetBox graphics: device type images and role colours': 'Grafica di NetBox: immagini dei tipi di dispositivo e colori dei ruoli',
    'Device type images where available, otherwise Network Design Center': 'Immagini dei tipi di dispositivo dove ci sono, altrimenti Network Design Center',
    'Drag to rotate · wheel to zoom · devices reaching the back in red':
        'Trascina per ruotare · rotellina per lo zoom · in rosso gli apparati che arrivano al fondo',
}
d = os.path.join(os.path.dirname(__file__), '..', 'netbox_rk', 'locale', 'it', 'LC_MESSAGES')
os.makedirs(d, exist_ok=True)
po = polib.POFile()
po.metadata = {'Project-Id-Version': 'netbox-rk', 'Language': 'it', 'MIME-Version': '1.0',
               'Content-Type': 'text/plain; charset=UTF-8', 'Content-Transfer-Encoding': '8bit',
               'Plural-Forms': 'nplurals=2; plural=(n != 1);'}
for k, v in IT.items():
    po.append(polib.POEntry(msgid=k, msgstr=v))
po.save(os.path.join(d, 'django.po')); po.save_as_mofile(os.path.join(d, 'django.mo'))
print(len(IT), 'traduzioni')
