from django.utils.translation import gettext_lazy as _

from dcim.models import Location, Rack, Site
from netbox.views import generic
from utilities.views import ViewTab, register_model_view

from .data import cfg, rack_payload, racks_payload
from .i18n import js_strings


def _room_racks(request, **flt):
    return Rack.objects.restrict(request.user, 'view').filter(**flt).select_related(
        'site', 'location', 'role').order_by('location__name', 'name')


@register_model_view(Rack, name='rk', path='rk')
class RackRKView(generic.ObjectView):
    queryset = Rack.objects.all()
    template_name = 'netbox_rk/rack.html'
    tab = ViewTab(label=_('Rack view'), permission='dcim.view_rack', weight=520)

    def get_extra_context(self, request, instance):
        return {
            'ndc': {'racks': [rack_payload(instance, request.user)], 'mode': 'rack', 'uh': cfg('unit_height'), 'style': cfg('style'),
                    'device': request.GET.get('device')},
            'ndc_i18n': js_strings(),
        }


class RoomView(generic.ObjectView):
    template_name = 'netbox_rk/room.html'
    tab = ViewTab(label=_('Rack room'), permission='dcim.view_rack', weight=1600,
                  badge=lambda obj: obj.racks.count() or None, hide_if_empty=True)
    room_filter = 'site'

    def get_extra_context(self, request, instance):
        racks = _room_racks(request, **{self.room_filter: instance})
        return {'ndc': {'racks': racks_payload(racks, request.user), 'mode': 'room', 'uh': 14, 'style': cfg('style')}, 'ndc_i18n': js_strings()}


@register_model_view(Site, name='rk', path='rk')
class SiteRoomView(RoomView):
    queryset = Site.objects.all()


@register_model_view(Location, name='rk', path='rk')
class LocationRoomView(RoomView):
    queryset = Location.objects.all()
    room_filter = 'location__in'

    def get_extra_context(self, request, instance):
        racks = _room_racks(request, location__in=instance.get_descendants(include_self=True))
        return {'ndc': {'racks': racks_payload(racks, request.user), 'mode': 'room', 'uh': 14, 'style': cfg('style')}, 'ndc_i18n': js_strings()}
