import json

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views import View

from .forms import SettingsForm
from .models import Settings
from .settings import KEY, STYLES, site_settings, user_prefs


class SettingsView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Impostazioni predefinite per tutti gli utenti."""
    permission_required = 'netbox_rk.view_settings'
    template = 'netbox_rk/settings.html'

    def ctx(self, request, form):
        return {'form': form, 'can_change': request.user.has_perm('netbox_rk.change_settings'),
                'effective': site_settings(), 'mine': user_prefs(request.user)}

    def get(self, request):
        form = SettingsForm(instance=Settings.load())
        return render(request, self.template, self.ctx(request, form))

    def post(self, request):
        if not request.user.has_perm('netbox_rk.change_settings'):
            return self.handle_no_permission()
        form = SettingsForm(request.POST, instance=Settings.load())
        if form.is_valid():
            form.save()
            messages.success(request, _('Settings saved'))
            return redirect('plugins:netbox_rk:settings')
        return render(request, self.template, self.ctx(request, form))


class PreferencesView(LoginRequiredMixin, View):
    """Salva le scelte fatte nella vista (grafica, zoom, etichette) nelle preferenze dell'utente."""

    def post(self, request):
        try:
            data = json.loads(request.body or b'{}')
        except ValueError:
            return HttpResponseBadRequest()
        conf = request.user.config
        if data.get('style') in STYLES:
            conf.set(KEY + 'style', data['style'], commit=False)
        for key, name, lo, hi in (('uh', 'unit_height', 14, 44), ('uhRoom', 'room_unit_height', 8, 30)):
            if key in data:
                try:
                    v = int(data[key])
                except (TypeError, ValueError):
                    return HttpResponseBadRequest()
                if lo <= v <= hi:
                    conf.set(KEY + name, str(v), commit=False)
        if isinstance(data.get('labels'), bool):
            conf.set(KEY + 'labels', 'on' if data['labels'] else 'off', commit=False)
        conf.save()
        return JsonResponse(user_prefs(request.user))
