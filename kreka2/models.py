import datetime
from datetime import timedelta
from dateutil import relativedelta
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import ForeignKey

class Radnik(models.Model):
    # LIČNI PODACI
    ime = models.CharField(max_length=50,blank=False)
    ime_oca = models.CharField(max_length=50,blank=False)
    prezime = models.CharField(max_length=50,blank=False)
    datum_rodjenja = models.DateField(blank=True, null=True)
    adresa = models.CharField(max_length=200, blank=True, null=True)
    mjesto_stanovanja=models.CharField(max_length=200, blank=True, null=True)
    telefon = models.CharField(max_length=20, blank=True, null=True)
    radni_broj = models.CharField(max_length=20, unique=True, null=True)
    datum_zaposlenja = models.DateField(blank=True, null=True)
    radno_mjesto = models.CharField(max_length=100,blank=False, choices=(
        ('rukovodilac_sluzbe', 'Rukovodilac službe'),
        ('strucni_saradnik', 'Stručni saradnik'),
        ('referent_sluzbe','Referent službe'),
        ('poslovodja', 'Poslovođa službe za proizvodnju'),
        ('nadzornik', 'Nadzornik službe za proizvodnju'),
        ('palioc', 'Palilac mina-lagumaš'),
        ('izdavac', 'Izdavač i dopremač eksploziva'),
        ('kopacI', 'Kopač I'),
        ('kopacII', 'Kopač II'),
        ('pomocnik_kopaca', 'Pomoćnik kopača'),
        ('kombajnista', 'Rukovalac mašine za izradu jamskih prostorija'),
        ('rguigr', 'Rukovaoc gumenih i grabuljastih transportera'),
        ('nk_radnik', 'NK radnik u jami'),
        ('rukovaoc_vitla', 'Rukovaoc vitla'),
        ('brigadir_dopreme', 'Brigadir dopreme repromaterijala u jami'),
        ('rukovaoc_sarfa', 'Rukovaoc jamske lokomotive')
        ))
    maticna_smjena = models.CharField(max_length=20,blank=False, choices=[
        ('I', 'Prva matična'),
        ('II', 'Druga matična'),
        ('III', 'Treća matična'),
        ('Ist', 'Prva stalna')
    ])
    status = models.CharField(max_length=20, choices=[
        ('radi', 'Na radu'),
        ('drugi_poslovi', 'Na radu u drugoj sluzbi'),
        ('bolovanje', 'Bolovanje'),
        ('neplaceno', 'Neplaćeno odsustvo'),
        ('placeno', 'Plaćeno odsustvo'),
        ('penzija', 'Penzija'),
        ('suspendovan', 'Suspendovan'),
        ('otpusten', 'Otpusten'),
    ], default='radi')

    # ISPITI - OSNOVNI PODACI
    kontrolni_ispit_datum = models.DateField(null=True, blank=True)
    strucni_ispit = models.CharField(max_length=20, choices=(('da', 'Da'), ('ne', 'Ne')))
    strucni_ispit_datum= models.DateField(null=True, blank=True)
    strojarski_ispit=models.CharField(max_length=20, choices=(('da', 'Da'), ('ne', 'Ne')))
    strojarski_ispit_datum = models.DateField(null=True, blank=True)

    # KVALIFIKACIJE
    osposobljen_za_radno_mjesto = models.CharField(max_length=20, choices=(('da', 'Da'), ('ne', 'Ne')))
    clan_cete_za_spasavanje = models.CharField(max_length=20, choices=(('da', 'Da'), ('ne', 'Ne')))

    # STATISTIKA (automatski računato)
    broj_disciplinskih = models.IntegerField(default=0)
    broj_povreda = models.IntegerField(default=0)
    def __str__(self):
        return f"{self.ime} {self.prezime} redni broj ({self.radni_broj})"
class RadnaOprema(models.Model):
    CHOICES=[
        ('nije_isteklo', 'Nije isteklo'),
        ('isteklo', 'Isteklo')
    ]
    radni_broj= models.ForeignKey(Radnik, on_delete=models.CASCADE, related_name='zaduzena_oprema')
    vrsta_opreme=models.CharField(choices=(('sljem', 'Sljem'), ('cizme', 'Cizme'),('prsluk', 'Prsluk'),
                                           ('odijelo','Odijelo'),('majica','Majica'),('cipele','Cipele'),
                                           ('rukavice','Rukavice'),('opasac','Opasac'),('mantil','Mantil')),blank=False,null=False)
    datum_zaduzenja=models.DateField(blank=False, null=False)
    datum_razduzenja=models.DateField(blank=False, null=False)
    rok_trajanja=models.FloatField(default=0,blank=False,null=False)
    status=models.CharField(blank=False,null=False,choices=CHOICES, default='nije_isteklo')
      # Example of usage in a model field

    def save(self, *args, **kwargs):
        # Pri spremanju u bazu na ovaj način postavljam rok trajanja zadužene opreme u mjesecima
        if self.vrsta_opreme == 'sljem':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe','strucni_saradnik','nadzornik','poslovodja'):
                self.rok_trajanja = 60
            else:
                self.rok_trajanja = 48

        if self.vrsta_opreme == 'cizme':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe','strucni_saradnik'):
                self.rok_trajanja = 18
            elif self.radni_broj.radno_mjesto == 'poslovodja':
                self.rok_trajanja = 15
            elif self.radni_broj.radno_mjesto == 'izdavac':
                self.rok_trajanja = 16
            else:
                self.rok_trajanja=12

        if self.vrsta_opreme == 'odijelo':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe','strucni_saradnik'):
                self.rok_trajanja = 24
            elif self.radni_broj.radno_mjesto == ('poslovodja'):
                self.rok_trajanja = 18
            elif self.radni_broj.radno_mjesto == ('izdavac'):
                self.rok_trajanja = 16
            else:
                self.rok_trajanja = 12

        if self.vrsta_opreme == 'prsluk':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe', 'strucni_saradnik'):
                self.rok_trajanja = 48
            else:
                self.rok_trajanja = 36

        if self.vrsta_opreme == 'majica':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe', 'strucni_saradnik'):
                self.rok_trajanja = 24
            elif self.radni_broj.radno_mjesto == ('poslovodja'):
                self.rok_trajanja = 18
            elif self.radni_broj.radno_mjesto == ('izdavac'):
                self.rok_trajanja = 16
            else:
                self.rok_trajanja = 12

        if self.vrsta_opreme == 'rukavice':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe', 'strucni_saradnik','poslovodja',
                                                'nadzornik','izdavac'):
                self.rok_trajanja = 12
            elif self.radni_broj.radno_mjesto == ('palioc'):
                self.rok_trajanja = 6
            else:
                self.rok_trajanja = 3

        if self.vrsta_opreme == 'opasac':
            if self.radni_broj.radno_mjesto in ('rukovodilac_sluzbe', 'strucni_saradnik','izdavac'):
                self.rok_trajanja = 48
            else:
                self.rok_trajanja = 36

        if self.vrsta_opreme == 'mantil':
            self.rok_trajanja = 72

        if self.vrsta_opreme == 'cipele':
            self.rok_trajanja = 48

        # Pri spremanju u bazu na ovaj način postavljam rok trajanja zadužene opreme u mjesecima
        if self.vrsta_opreme:
            self.datum_razduzenja = self.datum_zaduzenja + relativedelta.relativedelta(months=self.rok_trajanja)
        # Postavi status prije snimanja
        if self.datum_razduzenja < datetime.date.today():
            self.status = 'isteklo'
        else:
            self.status = 'nije_isteklo'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.radni_broj.ime} je zadužio ({self.vrsta_opreme}) za {self.rok_trajanja} dana"

class Uputstva(models.Model):
    naziv_uputstva = models.CharField(max_length=100,blank=False, null=False)
    sifra_uputstva = models.CharField(max_length=100, unique=True, blank=False, null=False)
    datum_uputstva = models.DateField(blank=False, null=False)

    def __str__(self):
        return f"{self.naziv_uputstva} - {self.sifra_uputstva}"

class PrimljenoUputstvo(models.Model):
    radnik=models.ForeignKey(Radnik, on_delete=models.CASCADE, related_name='zaduzeni_radnik')
    uputstvo=models.ForeignKey(Uputstva, on_delete=models.CASCADE, related_name='primljeno_uputstvo')
    uputstvo_primio=models.BooleanField(default=True)
    datum_primanja=models.DateField(blank=True, null=True)
    def __str__(self):
        return f"{self.uputstvo.naziv_uputstva} - {self.uputstvo.sifra_uputstva}"

