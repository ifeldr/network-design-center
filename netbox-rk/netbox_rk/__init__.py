from netbox.plugins import PluginConfig

__version__ = '0.3.0'


class RKConfig(PluginConfig):
    name = 'netbox_rk'
    verbose_name = 'NetBox RK'
    description = 'Rack, device and rack room views drawn like the Network Design Center simulator'
    version = __version__
    author = 'Lorenzo Garbi'
    base_url = 'rk'
    min_version = '4.0.0'
    default_settings = {
        # ruolo (slug o nome) o modello → disegno: patch, fo, cm, blank, shelf, sw, fw, router, hub, srv, ups, vde, unel, gen
        'role_kinds': {},
        # profondità in mm per disegno, usata dalla vista 3D
        'depths': {},
        # pannello con il frontale nella pagina del dispositivo
        'device_panel': True,
        # altezza di un'unità in pixel nella vista armadio
        'unit_height': 26,
        # grafica predefinita degli apparati: 'ndc' (simulatore), 'netbox' (immagini dei tipi di dispositivo
        # e blocchi colorati per ruolo, come le elevazioni di NetBox) o 'mixed' (immagini dove ci sono,
        # altrimenti il disegno del simulatore). Ogni utente la può cambiare dalla vista.
        'style': 'ndc',
    }

    def ready(self):
        super().ready()
        from . import views  # noqa: F401  registra le schede


config = RKConfig
