from django.urls import path

from . import views

urlpatterns = [
    path('', views.pocetna, name='pocetna'),
    path('dodavanje', views.dodavanje, name='dodavanje'),
    path('radna_oprema',views.radna_oprema, name='radna_oprema'),
    path('prikaz_pojedinosti/<int:radnik_id>/', views.prikaz_pojedinosti, name='prikaz_pojedinosti'),
    path('dodaj_uputstvo',views.dodaj_uputstvo, name='dodaj_uputstvo'),
    path('primljena_uputstva',views.primljena_uputstva, name='primljena_uputstva'),
    path('azuriraj-status/', views.azuriraj_status_view, name='azuriraj_status'),
    path('obrisi_zaduzenje_opreme/<int:radnik_id>/', views.obrisi_zaduzenje_opreme, name='obrisi_zaduzenje_opreme'),
    path('preuzmi_pdf/<int:radnik_id>/', views.preuzmi_pdf_radnika, name='preuzmi_pdf'),
    path('istekla_oprema_pdf/', views.istekla_oprema_pdf, name='istekla_oprema_pdf'),
    path('nepotpisana_uputstva_pdf', views.nepotpisana_uputstva_pdf, name='nepotpisana_uputstva_pdf'),
    path('obrisi_radnika/<int:radnik_id>/', views.obrisi_radnika, name='obrisi_radnika')
]
