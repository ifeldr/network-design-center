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
    'My preferences': 'Le mie preferenze', 'Defaults for everyone': 'Predefinite per tutti',
    'Rack graphics': 'Grafica degli armadi', 'Default': 'Predefinita',
    'How devices are drawn in the rack view, the rack room and the device front panel':
        'Come vengono disegnati gli apparati nella vista armadio, nella sala armadi e nel frontale del dispositivo',
    'Rack unit height': "Altezza dell'unità rack", 'Zoom of the rack view': 'Zoom della vista armadio',
    'Device labels in the rack view': 'Etichette degli apparati nella vista armadio',
    'Front panel on device pages': 'Frontale nella pagina del dispositivo', 'Shown': 'Visibile', 'Hidden': 'Nascosto',
    'Rack unit height (px)': "Altezza dell'unità rack (px)", 'Drawings by role or model': 'Disegni per ruolo o modello',
    'Depths by drawing (mm)': 'Profondità per disegno (mm)', 'NetBox RK settings': 'Impostazioni di NetBox RK',
    'Configuration file default': 'Quella del file di configurazione',
    'Default for every user; each user can choose another one in their preferences or in the view':
        'Predefinita per tutti gli utenti; ognuno può sceglierne un\'altra nelle preferenze o nella vista',
    'One per line: role slug, role name or device type model = drawing. Drawings: %(k)s':
        'Una per riga: slug o nome del ruolo, oppure modello del tipo di dispositivo = disegno. Disegni: %(k)s',
    'One per line, for the 3D view: drawing = millimetres, e.g. srv = 700':
        'Una per riga, per la vista 3D: disegno = millimetri, ad esempio srv = 700',
    'Line %(n)s is not valid: %(line)s': 'La riga %(n)s non è valida: %(line)s', 'Unknown drawing: %(k)s': 'Disegno sconosciuto: %(k)s',
    'Settings saved': 'Impostazioni salvate', 'Defaults for every user': 'Predefinite per tutti gli utenti',
    'You can view these settings but not change them.': 'Puoi vedere queste impostazioni ma non modificarle.',
    'Save': 'Salva', 'Settings in use': 'Impostazioni in uso', 'Default graphics': 'Grafica predefinita',
    'Default rack unit height': "Altezza predefinita dell'unità rack", 'Your graphics': 'La tua grafica',
    'Your rack unit height': "La tua altezza dell'unità rack",
    "Order of precedence: each user's preferences, then this page, then <code>PLUGINS_CONFIG['netbox_rk']</code> in <code>configuration.py</code>.":
        "Ordine di precedenza: le preferenze di ogni utente, poi questa pagina, poi <code>PLUGINS_CONFIG['netbox_rk']</code> in <code>configuration.py</code>.",
    'Change your own preferences': 'Cambia le tue preferenze', 'Settings': 'Impostazioni',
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
