from django.db import models
from django.utils.translation import gettext_lazy as _

STYLE_CHOICES = (
    ('ndc', 'Network Design Center'),
    ('netbox', 'NetBox'),
    ('mixed', _('Mixed')),
)


class Settings(models.Model):
    """Impostazioni predefinite per tutti gli utenti, modificabili dalla pagina del plugin (una sola riga)."""
    style = models.CharField(verbose_name=_('Graphics'), max_length=10, choices=STYLE_CHOICES, blank=True, default='')
    unit_height = models.PositiveSmallIntegerField(verbose_name=_('Rack unit height (px)'), null=True, blank=True)
    device_panel = models.BooleanField(verbose_name=_('Front panel on device pages'), null=True, blank=True)
    role_kinds = models.JSONField(verbose_name=_('Drawings by role or model'), default=dict, blank=True)
    depths = models.JSONField(verbose_name=_('Depths by drawing (mm)'), default=dict, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('NetBox RK settings')
        verbose_name_plural = _('NetBox RK settings')
        default_permissions = ('view', 'change')

    def __str__(self):
        return str(self._meta.verbose_name)

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first() or cls(pk=1)
