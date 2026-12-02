from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from dcim.models import Location, Rack, Site
from netbox.views import generic
from utilities.views import ViewTab, register_model_view

from .data import rack_payload, racks_payload
from .i18n import js_strings
from .settings import site_settings, user_prefs


def page_data(request, mode, racks, **extra):
    """Dati comuni delle viste: armadi, preferenze dell'utente, indirizzi per salvarle e cambiarle."""
    user = request.user
    return {
        'ndc': {'racks': racks, 'mode': mode, 'prefs': user_prefs(user), 'save': reverse('plugins:netbox_rk:preferences'),
                'links': {'prefs': reverse('account:preferences'),
                          'settings': reverse('plugins:netbox_rk:settings') if user.has_perm('netbox_rk.view_settings') else ''},
                **extra},
        'ndc_i18n': js_strings(),
    }


def _room_racks(request, **flt):
    return Rack.objects.restrict(request.user, 'view').filter(**flt).select_related(
        'site', 'location', 'role').order_by('location__name', 'name')


@register_model_view(Rack, name='rk', path='rk')
class RackRKView(generic.ObjectView):
    queryset = Rack.objects.all()
    template_name = 'netbox_rk/rack.html'
    tab = ViewTab(label=_('Rack view'), permission='dcim.view_rack', weight=520)

    def get_extra_context(self, request, instance):
        return page_data(request, 'rack', [rack_payload(instance, request.user, settings=site_settings())],
                         device=request.GET.get('device'))


class RoomView(generic.ObjectView):
    template_name = 'netbox_rk/room.html'
    tab = ViewTab(label=_('Rack room'), permission='dcim.view_rack', weight=1600,
                  badge=lambda obj: obj.racks.count() or None, hide_if_empty=True)

    def racks(self, request, instance):
        return _room_racks(request, site=instance)

    def get_extra_context(self, request, instance):
        return page_data(request, 'room', racks_payload(self.racks(request, instance), request.user))


@register_model_view(Site, name='rk', path='rk')
class SiteRoomView(RoomView):
    queryset = Site.objects.all()


@register_model_view(Location, name='rk', path='rk')
class LocationRoomView(RoomView):
    queryset = Location.objects.all()

    def racks(self, request, instance):
        return _room_racks(request, location__in=instance.get_descendants(include_self=True))
