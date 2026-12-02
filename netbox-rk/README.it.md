# NetBox RK – gli armadi del Network Design Center dentro NetBox

Plugin per NetBox che disegna armadi, apparati e sale con la grafica del simulatore
[Network Design Center](https://ifeldr.github.io/network-design-center/): frontali realistici, ogni
porta con il suo cavo, la vista 3D dell'armadio e una pagina con tutti gli armadi di un sito.

Non c'è niente da configurare e non aggiunge tabelle al database: il plugin legge quello che è già in
NetBox (armadi, dispositivi, tipi di dispositivo, interfacce, porte frontali e posteriori, prese di
alimentazione, cavi, prenotazioni).

🇬🇧 [Read in English](README.md)

![Vista armadio](docs/img/rack-it.png)

## Funzioni

- Scheda **Vista armadio** su ogni armadio:
  - **fronte** e **retro**: il retro mostra le porte posteriori dei patch panel e il dietro degli
    apparati a profondità piena;
  - **3D**: apparati con la loro altezza e profondità, si ruota trascinando, zoom con la rotellina;
  - zoom, etichette con nome e modello, prenotazioni come unità tratteggiate;
  - elenco degli apparati non montati nelle unità.
- **Ogni porta è una porta di NetBox**: arancione se cablata (o del colore del cavo, se impostato), con
  un suggerimento che mostra l'altro capo, l'etichetta e lo stato del cavo. Clic su una porta per aprirla,
  clic su un apparato per aprirlo.
- Scheda **Sala armadi** su siti e location: tutti gli armadi affiancati, raggruppati per location.
- Riquadro **Frontale** nella pagina del dispositivo, con le porte e quante sono collegate.
- **Grafica a scelta** dalla vista, salvata nelle preferenze NetBox dell'utente (lo segue su qualsiasi browser):
  - **NDC**: i disegni del simulatore descritti sopra;
  - **NetBox**: l'aspetto nativo di NetBox, con le immagini frontali e posteriori dei tipi di dispositivo e
    blocchi colorati secondo il ruolo per i tipi senza immagini, come nelle elevazioni di NetBox;
  - **Misto**: le immagini dei tipi di dispositivo dove le hai caricate, il disegno del simulatore per tutto il resto.
- Riconosce 31 marche (MikroTik, Ubiquiti, HPE/Aruba, Cisco, Fortinet, Synology, Dell, APC…) e disegna
  patch panel, cassetti ottici, passacavi, pannelli ciechi, switch, router, firewall, server, UPS e PDU.
- Tema chiaro e scuro, italiano e inglese.
- Rispetta i permessi di NetBox: ognuno vede solo gli apparati e le porte che può vedere.

| Suggerimento su una porta | Vista 3D |
|---|---|
| ![Suggerimento](docs/img/tooltip.png) | ![3D](docs/img/3d.png) |

| Sala armadi | Retro | Tema scuro |
|---|---|---|
| ![Sala](docs/img/room.png) | ![Retro](docs/img/rear.png) | ![Scuro](docs/img/rack-dark.png) |

![Grafica di NetBox](docs/img/style-netbox.png)

## Compatibilità

Sviluppato e provato con **NetBox 4.7.6** (Python 3.12 e 3.13). Richiede NetBox 4.0 o successivo.

## Installazione

```bash
source /opt/netbox/venv/bin/activate
pip install "git+https://github.com/ifeldr/network-design-center.git#subdirectory=netbox-rk"
```

Per mantenerlo negli aggiornamenti di NetBox, aggiungilo a `local_requirements.txt`:

```
git+https://github.com/ifeldr/network-design-center.git#subdirectory=netbox-rk
```

Attivalo in `configuration.py`:

```python
PLUGINS = ['netbox_rk']
```

Poi crea la tabella del plugin, raccogli i file statici e riavvia NetBox:

```bash
cd /opt/netbox/netbox
python manage.py migrate
python manage.py collectstatic --no-input
sudo systemctl restart netbox netbox-rq
```

Con **netbox-docker** aggiungi il pacchetto a `plugin_requirements.txt` e il plugin a
`configuration/plugins.py`, poi ricostruisci l'immagine.

## Come vengono disegnati gli apparati

Il disegno si sceglie dal **ruolo** del dispositivo (e dal modello), poi dai suoi componenti:

| Disegno | Riconosciuto da |
|---|---|
| Patch panel | ruolo con *patch*, *permutazione*, *pannello*; oppure solo porte frontali |
| Cassetto ottico | ruolo con *fibra*, *ottico*, *ODF*, *cassetto*; oppure porte frontali LC/SC/MPO |
| Passacavi / pannello cieco / ripiano | *passacavi*, *cable manager* / *cieco*, *blank* / *ripiano*, *shelf* |
| Switch, router, firewall | *switch*; *router*, *gateway*; *firewall*, *UTM*; oppure molte interfacce in 1–2 U |
| Server | *server*, *NAS*, *storage*, *NVR*; oppure 2 U o più con poche interfacce |
| UPS, PDU | *UPS*; *PDU*, *multipresa*, *ciabatta*; oppure molte prese di alimentazione |

Le interfacce in rame diventano porte RJ45, quelle ottiche gabbie SFP; le interfacce virtuali, LAG e
wireless non vengono disegnate. La marca si ricava dal nome del produttore.

## Impostazioni dal web

Tutto si imposta dall'interfaccia web di NetBox, senza toccare `configuration.py`:

- **Ogni utente**: *Preferenze → Plugin* (grafica, altezza dell'unità rack, etichette, frontale nella pagina
  del dispositivo). Anche le scelte fatte nella vista (pulsanti della grafica, zoom, etichette) vengono salvate lì.
- **Predefinite per tutti**: *Plugin → NetBox RK → Impostazioni*, per chi ha il permesso
  `netbox_rk.view_settings` (per vederle) e `netbox_rk.change_settings` (per modificarle); i superutenti li hanno
  entrambi. Qui si impostano anche il disegno per ruolo o modello e le profondità per la vista 3D.

Ordine di precedenza: le preferenze dell'utente, poi la pagina Impostazioni, poi `PLUGINS_CONFIG` in `configuration.py`.

Nella barra della vista ci sono i collegamenti a entrambe le pagine.

![Pagina delle impostazioni](docs/img/settings.png)

## File di configurazione

Tutte le impostazioni sono facoltative e si possono sovrascrivere dal web come descritto sopra:

```python
PLUGINS_CONFIG = {
    'netbox_rk': {
        # slug o nome del ruolo, oppure modello → disegno
        # patch, fo, cm, blank, shelf, sw, fw, router, hub, srv, ups, vde, unel, gen
        'role_kinds': {'core': 'sw', 'odf': 'fo'},
        # profondità in mm per disegno, usata dalla vista 3D (i tipi a profondità piena usano quella dell'armadio)
        'depths': {'srv': 700},
        # riquadro «Frontale» nella pagina del dispositivo
        'device_panel': True,
        # altezza di un'unità in pixel (ogni utente la cambia con lo zoom)
        'unit_height': 26,
        # grafica predefinita: 'ndc', 'netbox' (immagini dei tipi di dispositivo e colori dei ruoli) o 'mixed'
        # (immagini dove ci sono, altrimenti il disegno del simulatore); ogni utente la cambia dalla vista
        'style': 'ndc',
    },
}
```

La profondità dell'armadio è la *profondità di montaggio* o, se manca, quella esterna.

## Sviluppo

```bash
python -m unittest discover tests          # prove della classificazione, senza NetBox
python tools/build_css.py ../assets/rack-designer/rack-designer.css tools/rk-extra.css > netbox_rk/static/netbox_rk/rk.css
python tools/build_locale.py               # traduzioni italiane
```

Il foglio di stile è generato da quello del simulatore, con ogni regola limitata al contenitore `.ndc`
per non toccare lo stile di NetBox. `tools/seed_demo.py` crea il sito di esempio usato per le schermate e
per la prova `tests/netbox_smoke.py`, che il workflow di GitHub esegue su un NetBox vero.
