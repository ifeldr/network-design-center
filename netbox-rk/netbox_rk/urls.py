from django.urls import path

from .settings_views import PreferencesView, SettingsView

urlpatterns = [
    path('settings/', SettingsView.as_view(), name='settings'),
    path('preferences/', PreferencesView.as_view(), name='preferences'),
]
