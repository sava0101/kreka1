from django.contrib import admin
from django.db import models  # Ispravan import za models.DateField
from django.forms.widgets import DateInput  # Dodano za prilagođeni datum widget
from .models import Radnik, Uputstva, PrimljenoUputstvo

@admin.register(Radnik)
class RadnikAdmin(admin.ModelAdmin):  # Ispravljen naziv klase
    # Formfield overrides za prilagođeni widget za DateField
    formfield_overrides = {
        models.DateField: {'widget': DateInput(attrs={
            'type': 'date',
            'placeholder': 'dd/mm/yyyy'
        }, format='%d/%m/%Y')}
    }

    list_display = (
        'ime',
        'ime_oca',
        'prezime',
        'datum_rodjenja',
        'adresa',
        'mjesto_stanovanja',
        'telefon',
        'radni_broj',
        'datum_zaposlenja',
        'radno_mjesto',
        'maticna_smjena',
        'status',
        'kontrolni_ispit_datum',
        'strucni_ispit',
        'strucni_ispit_datum',
        'strojarski_ispit',
        'strojarski_ispit_datum',
        'osposobljen_za_radno_mjesto',
        'clan_cete_za_spasavanje',
        'broj_disciplinskih',
        'broj_povreda'
    )
    search_fields = ('ime', 'prezime', 'radni_broj')  # Pretraga po ključnim poljima

@admin.register(Uputstva)
class UputstvaAdmin(admin.ModelAdmin):
    formfield_overrides = {
        models.DateField: {'widget': DateInput(attrs={
            'type': 'date',
            'placeholder': 'dd/mm/yyyy'
        }, format='%d/%m/%Y')}
    }

    list_display = (
        'naziv_uputstva',
        'sifra_uputstva',
        'datum_uputstva',
    )
    search_fields = ('naziv_uputstva', 'sifra_uputstva')

@admin.register(PrimljenoUputstvo)
class PrimljenoUputstvoAdmin(admin.ModelAdmin):
    formfield_overrides = {
        models.DateField: {'widget': DateInput(attrs={
            'type': 'date',
            'placeholder': 'dd/mm/yyyy'
        }, format='%d/%m/%Y')}
    }

    list_display = (
        'radnik',
        'uputstvo',
        'uputstvo_primio',
        'datum_primanja',
    )
    list_filter = ('uputstvo_primio', 'uputstvo')
    search_fields = ('radnik__ime', 'radnik__prezime', 'uputstvo__naziv_uputstva')
