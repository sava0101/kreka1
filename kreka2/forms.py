from django import forms
import datetime
from datetime import timedelta
from .models import Radnik, RadnaOprema, Uputstva, PrimljenoUputstvo
from django.core.exceptions import ValidationError
radnici = Radnik.objects.all()
class IzaberiRadnikaForm(forms.Form):
    radnik = forms.ModelChoiceField(queryset=radnici)

class RadnikForm(forms.ModelForm):
    class Meta:
        model = Radnik
        fields = [
            'ime', 'ime_oca', 'prezime', 'datum_rodjenja', 'adresa', 'mjesto_stanovanja',
            'telefon', 'radni_broj', 'datum_zaposlenja', 'radno_mjesto', 'maticna_smjena',
            'status', 'kontrolni_ispit_datum', 'strucni_ispit', 'strucni_ispit_datum',
            'strojarski_ispit', 'strojarski_ispit_datum', 'osposobljen_za_radno_mjesto',
            'clan_cete_za_spasavanje', 'broj_disciplinskih', 'broj_povreda'
        ]
        widgets = {
            'datum_rodjenja': forms.DateInput(attrs={'type': 'date'}),
            'datum_zaposlenja': forms.DateInput(attrs={'type': 'date'}),
            'kontrolni_ispit_datum': forms.DateInput(attrs={'type': 'date'}),
            'strucni_ispit_datum': forms.DateInput(attrs={'type': 'date'}),
            'strojarski_ispit_datum': forms.DateInput(attrs={'type': 'date'}),
        }
    def clean(self):
        cleaned_data=super().clean()
        ime = self.cleaned_data.get('ime')
        ime_oca = self.cleaned_data.get('ime_oca')
        prezime = self.cleaned_data.get('prezime')
        datum_rodjenja = self.cleaned_data.get('datum_rodjenja')
        adresa = self.cleaned_data.get('adresa')
        mjesto_stanovanja = self.cleaned_data.get('mjesto_stanovanja')
        telefon = self.cleaned_data.get('telefon')
        radni_broj = self.cleaned_data.get('radni_broj')
        datum_zaposlenja = self.cleaned_data.get('datum_zaposlenja')
        radno_mjesto = self.cleaned_data.get('radno_mjesto')
        maticna_smjena = self.cleaned_data.get('maticna_smjena')
        status = self.cleaned_data.get('status')
        kontrolni_ispit_datum = self.cleaned_data.get('kontrolni_ispit_datum')
        strucni_ispit = self.cleaned_data.get('strucni_ispit')
        strucni_ispit_datum = self.cleaned_data.get('strucni_ispit_datum')
        strojarski_ispit = self.cleaned_data.get('strojarski_ispit')
        strojarski_ispit_datum = self.cleaned_data.get('strojarski_ispit_datum')
        osposobljen_za_radno_mjesto = self.cleaned_data.get('osposobljen_za_radno_mjesto')
        clan_cete_za_spasavanje = self.cleaned_data.get('clan_cete_za_spasavanje')
        broj_disciplinskih = self.cleaned_data.get('broj_disciplinskih')
        broj_povreda = self.cleaned_data.get('broj_povreda')

        # Provjere i specifične greške za svako polje
        if ime and ime[0].islower():
            self.add_error('ime', "Ime mora početi velikim slovom!")
        if ime_oca and ime_oca[0].islower():
            self.add_error('ime_oca', "Ime oca mora početi velikim slovom!")
        if prezime and prezime[0].islower():
            self.add_error('prezime', "Prezime mora početi velikim slovom!")
        if datum_rodjenja and datum_rodjenja.year < 1900:
            self.add_error('datum_rodjenja', "Datum rođenja mora biti validan!")
        if not adresa:
            self.add_error('adresa', "Adresa je obavezna!")
        if not mjesto_stanovanja:
            self.add_error('mjesto_stanovanja', "Mjesto stanovanja je obavezno!")
        if telefon and not telefon.isdigit():
            self.add_error('telefon', "Telefon može sadržavati samo brojke!")
        if not radni_broj:
            self.add_error('radni_broj', "Radni broj je obavezno polje!")
        if not radno_mjesto:
            self.add_error('radno_mjesto', "Radno mjesto je obavezno polje!")
        if not maticna_smjena:
            self.add_error('maticna_smjena', "Matična smjena je obavezno polje!")
        if not status:
            self.add_error('status', "Status je obavezno polje!")
        if kontrolni_ispit_datum and kontrolni_ispit_datum.year < 2020:
            self.add_error('kontrolni_ispit_datum', "Datum kontrolnog ispita nije validan!")
        if strucni_ispit not in ['da', 'ne']:
            self.add_error('strucni_ispit', "Stručni ispit mora biti 'da' ili 'ne'!")
        if strojarski_ispit not in ['da', 'ne']:
            self.add_error('strojarski_ispit', "Strojarski ispit mora biti 'da' ili 'ne'!")
        if strucni_ispit == 'ne' and strucni_ispit_datum:
            self.add_error('strucni_ispit_datum', "Datum stručnog ispita ne može biti unesen ako stručni ispit nije položen!")
        elif strucni_ispit == 'da' and not strucni_ispit_datum:
            self.add_error('strucni_ispit_datum', "Datum stručnog ispita je obavezno polje ako je stručni ispit položen!")
        if strojarski_ispit == 'ne' and strojarski_ispit_datum:
            self.add_error('strojarski_ispit_datum', "Datum strojarskog ispita ne može biti unesen ako strojarski ispit nije položen!")
        elif strojarski_ispit == 'da' and not strojarski_ispit_datum:
            self.add_error('strojarski_ispit_datum', "Datum strojarskog ispita je obavezno polje ako je strojarski ispit položen!")        
        if broj_disciplinskih and broj_disciplinskih < 0:
            self.add_error('broj_disciplinskih', "Broj disciplinskih prekršaja ne može biti negativan!")
        if broj_povreda and broj_povreda < 0:
            self.add_error('broj_povreda', "Broj povreda ne može biti negativan!")
        if radno_mjesto == 'nk_radnik'and kontrolni_ispit_datum:
                self.add_error('kontrolni_ispit_datum','NK radnik ne može podlijegati kontrolnom ispitivanju!')

        return cleaned_data
class RadnaOpremaForm(forms.ModelForm):
    class Meta:
        model = RadnaOprema
        fields = [
            'radni_broj',
            'vrsta_opreme',
            'datum_zaduzenja',
        ]
        widgets={
            'datum_zaduzenja': forms.DateInput(attrs={'type': 'date'}),
        }
    def clean(self):
        cleaned_data = super().clean()
        today = datetime.date.today()
        radni_broj=cleaned_data.get('radni_broj')
        vrsta_opreme=cleaned_data.get('vrsta_opreme')
        datum_zaduzenja=cleaned_data.get('datum_zaduzenja')
        
        if RadnaOprema.objects.filter(radni_broj=radni_broj, vrsta_opreme=vrsta_opreme,
                              status='nije_isteklo').exists():
            self.add_error('radni_broj', 'Radnik je već zadužen')

        if radni_broj and datum_zaduzenja and radni_broj.datum_zaposlenja and datum_zaduzenja < radni_broj.datum_zaposlenja:
            self.add_error('datum_zaduzenja', "Datum zaduženja ne može biti prije datuma zaposlenja radnika!")
        
        if datum_zaduzenja: 
            if datum_zaduzenja  > today:
                self.add_error('datum_zaduzenja', "Datum zaduženja ne može biti u budućnosti!")
            # Validacija mantila
        if (vrsta_opreme == 'mantil' and radni_broj and
                radni_broj.radno_mjesto not in ['rukovodilac_sluzbe', 'strucni_saradnik', 'referent_sluzbe',
                                                'poslovodja']):
            self.add_error('vrsta_opreme', 'Mantili nisu dostupni za ova radna mjesta!')
        if (vrsta_opreme == 'cipele' and radni_broj and radni_broj.radno_mjesto not in ['rukovodilac_sluzbe', 'strucni_saradnik', 'referent_sluzbe',
                                                'poslovodja']):
            self.add_error('vrsta_opreme', 'Cipele nisu dostupne za ova radna mjesta!')
        if (vrsta_opreme and radni_broj and radni_broj.radno_mjesto=='referent_sluzbe'):
            self.add_error('vrsta_opreme', 'Referent sluzbe ne zadužuje opremu!')
        return cleaned_data

class UputstvaForm(forms.ModelForm):
    class Meta:
        model = Uputstva
        fields=['naziv_uputstva','sifra_uputstva','datum_uputstva']
        widgets={
            'datum_uputstva': forms.DateInput(attrs={'type': 'date'})
        }
    def clean(self):
        cleaned_data=super().clean()
        datum_uputstva=self.cleaned_data.get('datum_uputstva')
        today = datetime.date.today()
        if datum_uputstva and datum_uputstva > today:
            self.add_error('datum_uputstva', "Datum uputstva ne može biti u budućnosti!")
        return cleaned_data

class PrimljenoUputstvoForm(forms.ModelForm):
    class Meta:
        model = PrimljenoUputstvo
        fields = ['radnik', 'uputstvo', 'datum_primanja']
        widgets = {
            'datum_primanja': forms.DateInput(attrs={'type': 'date'}),
        }
    def clean(self):
        cleaned_data = super().clean()
        datum_primanja = self.cleaned_data.get('datum_primanja')
        radnik = self.cleaned_data.get('radnik')
        datum_zaposlenja = radnik.datum_zaposlenja if radnik else None
        today = datetime.date.today()
        if datum_primanja and datum_primanja > today:
            self.add_error('datum_primanja', "Datum primanja ne može biti u budućnosti!")
        if datum_primanja and datum_zaposlenja and datum_primanja < datum_zaposlenja:
            self.add_error('datum_primanja', "Datum primanja ne može biti prije datuma zaposlenja radnika!")

        uputstvo = self.cleaned_data.get('uputstvo')
        radnik=self.cleaned_data.get('radnik')

        if uputstvo is None:
            self.add_error('uputstvo', "Uputstvo nije odabrano!")
        else:
            datum_uputstva = uputstvo.datum_uputstva
            if datum_primanja and radnik and datum_uputstva and datum_primanja < datum_uputstva:
                self.add_error('datum_primanja', f"Radnik {radnik.ime} nije mogao zadužiti Uputstvo"
                                                " prije nego što je izašlo! ")
        if radnik is None:
            self.add_error('radnik', "Radnik nije odabran!")
        if PrimljenoUputstvo.objects.filter(uputstvo=uputstvo, radnik=radnik):
            self.add_error('radnik', "Radnik je već zadužen za ovo uputstvo!")
        return cleaned_data