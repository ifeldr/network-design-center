# NetBox RK – rack views from the Network Design Center

A NetBox plugin that draws your racks, devices and rack rooms with the graphics of the
[Network Design Center](https://ifeldr.github.io/network-design-center/) simulator: realistic
faceplates, every port with its cable, a 3D view of the rack and a page with all the racks of a site.

Nothing to configure and no new database tables: the plugin reads what is already in NetBox
(racks, devices, device types, interfaces, front and rear ports, power outlets, cables, reservations).

🇮🇹 [Leggi in italiano](README.it.md)

![Rack view](docs/img/rack-en.png)

## Features

- **Rack view** tab on every rack:
  - **front** and **rear**: the rear shows the rear ports of patch panels and the back of full-depth devices;
  - **3D**: devices drawn with their height and depth, drag to rotate, wheel to zoom;
  - zoom, labels with device name and model, reservations shown as hatched units;
  - devices not mounted in a unit listed under the rack.
- **Every port is a real NetBox port**: orange when cabled (or the cable colour, when set), with a
  tooltip showing the far end, cable label and status. Click a port to open it, click a device to open it.
- **Rack room** tab on sites and locations: all the racks side by side, grouped by location.
- **Front panel** card on the device page, with the ports and how many are connected.
- **Choose the graphics** from the view, saved in the user's NetBox preferences (it follows the user on any browser):
  - **NDC**: the simulator drawings described above;
  - **NetBox**: NetBox's own look, with the front and rear images of the device types and role-coloured
    blocks for the types without images, like the native rack elevations;
  - **Mixed**: device type images where you uploaded them, the simulator drawing for everything else.
- Faceplates recognise 31 brands (MikroTik, Ubiquiti, HPE/Aruba, Cisco, Fortinet, Synology, Dell, APC…)
  and draw patch panels, fibre cassettes, cable managers, blanking panels, switches, routers, firewalls,
  servers, UPS and PDUs.
- Light and dark theme, English and Italian.
- Respects NetBox permissions: users only see the devices and ports they are allowed to view.

| Tooltip on a port | 3D view |
|---|---|
| ![Tooltip](docs/img/tooltip.png) | ![3D](docs/img/3d.png) |

| Rack room | Rear view | Dark theme |
|---|---|---|
| ![Rack room](docs/img/room.png) | ![Rear](docs/img/rear.png) | ![Dark](docs/img/rack-dark.png) |

![Device front panel](docs/img/device.png)

![NetBox graphics](docs/img/style-netbox.png)

## Compatibility

Developed and tested with **NetBox 4.7.6** (Python 3.12 and 3.13). It requires NetBox 4.0 or later.

## Installation

```bash
source /opt/netbox/venv/bin/activate
pip install "git+https://github.com/ifeldr/network-design-center.git#subdirectory=netbox-rk"
```

To keep it across NetBox upgrades, add it to `local_requirements.txt`:

```
git+https://github.com/ifeldr/network-design-center.git#subdirectory=netbox-rk
```

Enable it in `configuration.py`:

```python
PLUGINS = ['netbox_rk']
```

Then create the plugin table, collect the static files and restart NetBox:

```bash
cd /opt/netbox/netbox
python manage.py migrate
python manage.py collectstatic --no-input
sudo systemctl restart netbox netbox-rq
```

With **netbox-docker**, add the package to `plugin_requirements.txt` and the plugin to
`configuration/plugins.py`, then rebuild the image.

## How devices are drawn

The drawing is chosen from the device **role** (and model), then from its components:

| Drawing | Recognised by |
|---|---|
| Patch panel | role with *patch*, *permutazione*, *pannello*; or front ports only |
| Fibre cassette | role with *fiber*, *fibra*, *ottico*, *ODF*, *cassetto*; or mostly LC/SC/MPO front ports |
| Cable manager / blanking panel / shelf | *cable manager*, *passacavi* / *blank*, *cieco* / *shelf*, *ripiano* |
| Switch, router, firewall | *switch*; *router*, *gateway*; *firewall*, *UTM*; or many interfaces in 1–2 U |
| Server | *server*, *NAS*, *storage*, *NVR*; or 2 U and more with few interfaces |
| UPS, PDU | *UPS*; *PDU*, *power strip*, *multipresa*; or many power outlets |

Copper interfaces become RJ45 ports, optical interfaces become SFP cages; virtual, LAG and wireless
interfaces are skipped. The brand comes from the manufacturer name.

## Settings from the web

Everything can be set from the NetBox web interface, without touching `configuration.py`:

- **Each user**: *Preferences → Plugins* (graphics, rack unit height, labels, front panel on device pages).
  The choices made in the view (graphics buttons, zoom, labels) are saved there too.
- **Defaults for everyone**: *Plugins → NetBox RK → Settings*, for users with the
  `netbox_rk.view_settings` permission (to read) and `netbox_rk.change_settings` (to edit); superusers have
  both. Here you also set the drawing by role or model and the depths for the 3D view.

Order of precedence: the user's preferences, then the Settings page, then `PLUGINS_CONFIG` in `configuration.py`.

The view bar has links to both pages.

![Settings page](docs/img/settings.png)

## Configuration file

All settings are optional and can be overridden from the web as described above:

```python
PLUGINS_CONFIG = {
    'netbox_rk': {
        # role slug, role name or device type model → drawing
        # patch, fo, cm, blank, shelf, sw, fw, router, hub, srv, ups, vde, unel, gen
        'role_kinds': {'core': 'sw', 'odf': 'fo'},
        # depth in mm by drawing, used by the 3D view (full-depth device types use the rack depth)
        'depths': {'srv': 700},
        # show the "Front panel" card on device pages
        'device_panel': True,
        # height of one rack unit in pixels (each user can change it with the zoom)
        'unit_height': 26,
        # default graphics: 'ndc', 'netbox' (device type images and role colours) or 'mixed'
        # (images where available, simulator drawing otherwise); each user can change it from the view
        'style': 'ndc',
    },
}
```

The rack depth comes from the rack's *mounting depth* or, if missing, from its outer depth.

## Development

```bash
python -m unittest discover tests          # classification tests, NetBox not needed
python tools/build_css.py ../assets/rack-designer/rack-designer.css tools/rk-extra.css > netbox_rk/static/netbox_rk/rk.css
python tools/build_locale.py               # Italian translations
```

The stylesheet is generated from the simulator's own CSS, scoped under `.ndc` so it does not touch
NetBox styles. `tools/seed_demo.py` creates the demo site used for the screenshots and for the
integration test `tests/netbox_smoke.py`, which the GitHub workflow runs against a real NetBox.

## Related

- [Network Design Center](https://ifeldr.github.io/network-design-center/): the browser app to design
  racks and floor plans, which can sync projects with NetBox via API.
