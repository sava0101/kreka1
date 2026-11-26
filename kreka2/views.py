#user name = 'elma' password = 'elmaemir'
import reportlab
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
from reportlab.lib.utils import simpleSplit
import io
import datetime

from django.http import HttpResponse,JsonResponse
from django.shortcuts import render,redirect, get_object_or_404
from django.db.models import Q
from .models import *
from .forms import *

try:
    pdfmetrics.registerFont(TTFont("CustomFont", "arial.ttf"))
    pdfmetrics.registerFont(TTFont("CustomFont-Bold", "arialbd.ttf"))
except:
    # Ako si na Linux serveru, DejaVu Sans je obično dostupan
    pdfmetrics.registerFont(TTFont("CustomFont", "DejaVuSans.ttf"))
    pdfmetrics.registerFont(
        TTFont("CustomFont-Bold", "DejaVuSans-Bold.ttf")
    )

def pocetna(request):
    today=datetime.date.today()
    radnasnaga_sistematizacija = {
        "ukupno": 225,
        "rukovodilac_sluzbe": 1,
        "strucni_saradnik": 1,
        "referent_sluzbe":1,
        "poslovodja": 1,
        "nadzornik": 5,
        "palioc": 22,
        'izdavac': 2,
        "kopacI": 40,
        "kopacII": 40,
        "pomocnik_kopaca": 33,
        "kombajnista": 4,
        "rguigr": 42,
        "nk_radnik": 20,
        "rukovaoc_vitla": 4,
        "brigadir_dopreme": 3,
        "rukovaoc_sarfa": 6,

    }
    radnasnaga_ukupno = {
        "ukupno": Radnik.objects.count(),
        "rukovodilac_sluzbe": Radnik.objects.filter(
            radno_mjesto="rukovodilac_sluzbe"
        ).count(),
        "strucni_saradnik": Radnik.objects.filter(radno_mjesto="strucni_saradnik").count(),
        "referent_sluzbe": Radnik.objects.filter(radno_mjesto="referent_sluzbe").count(),
        "poslovodja": Radnik.objects.filter(radno_mjesto="poslovodja").count(),
        "nadzornik": Radnik.objects.filter(radno_mjesto="nadzornik").count(),
        "palioc": Radnik.objects.filter(radno_mjesto="palioc").count(),
        "izdavac": Radnik.objects.filter(radno_mjesto="izdavac").count(),
        "kopacI": Radnik.objects.filter(radno_mjesto="kopacI").count(),
        "kopacII": Radnik.objects.filter(radno_mjesto="kopacII").count(),
        "pomocnik_kopaca": Radnik.objects.filter(
            radno_mjesto="pomocnik_kopaca"
        ).count(),
        "kombajnista": Radnik.objects.filter(radno_mjesto="kombajnista").count(),
        "rguigr": Radnik.objects.filter(radno_mjesto="rguigr").count(),
        "nk_radnik": Radnik.objects.filter(radno_mjesto="nk_radnik").count(),
        "rukovaoc_vitla": Radnik.objects.filter(
            radno_mjesto="rukovaoc_vitla"
        ).count(),
        "brigadir_dopreme": Radnik.objects.filter(
            radno_mjesto="brigadir_dopreme"
        ).count(),
        "rukovaoc_sarfa": Radnik.objects.filter(
            radno_mjesto="rukovaoc_sarfa"
        ).count(),
    }

    nazivi = dict(Radnik._meta.get_field("radno_mjesto").choices)
    sistematizacija_ukupno = radnasnaga_sistematizacija.pop("ukupno", 225)
    stvarno_ukupno = radnasnaga_ukupno.pop("ukupno", Radnik.objects.count())
    spakovani_podaci = zip(
        nazivi.values(), radnasnaga_sistematizacija.values(), radnasnaga_ukupno.values()
    )

    podaci_sluzba={
    'Član čete za spasavanje' : Radnik.objects.filter(clan_cete_za_spasavanje='da').count(),
    'Stručni ispit' : Radnik.objects.filter(strucni_ispit='da').count(),
    'Radnika na radu': Radnik.objects.filter(status='radi').count(),
    'Radnika na bolovanju' : Radnik.objects.filter(status='bolovanje').count(),
    }

    kontrolni_radnici = Radnik.objects.filter(
        Q(kontrolni_ispit_datum__isnull=True)
        | Q(kontrolni_ispit_datum__lt= today - timedelta(days=365))
    )

    forma=IzaberiRadnikaForm()
    if request.method == "POST":
        forma = IzaberiRadnikaForm(request.POST)
        if forma.is_valid():  # Validiraj formu
            radnik = forma.cleaned_data['radnik']  # Dohvati odabranog radnika iz forme
            return redirect('prikaz_pojedinosti', radnik.id)
    return render(request, 'kreka1/pocetna.html', context={'forma':forma,'radnici':radnici,
                                                           'spakovani_podaci':spakovani_podaci,'sistematizacija_ukupno':sistematizacija_ukupno,
                                                           'stvarno_ukupno':stvarno_ukupno,'podaci_sluzba':podaci_sluzba,
                                                           'kontrolni_radnici':kontrolni_radnici})

def prikaz_pojedinosti(request, radnik_id):
    radnik = get_object_or_404(Radnik, id=radnik_id)  # Dohvati radnika na osnovu ID-a
    return render(request, 'kreka1/prikaz_pojedinosti.html', context={'radnik': radnik})

def obrisi_radnika(request, radnik_id):
    radnik = get_object_or_404(Radnik, id=radnik_id)
    radnik.delete()
    return redirect('pocetna')
def dodavanje(request):

    forma = RadnikForm()
    if request.method=='POST':
        forma=RadnikForm(request.POST)
        if forma.is_valid():
            forma.save()
            return redirect('dodavanje')
        if not forma.is_valid():
            greske = forma.errors
            return render(request, 'kreka1/dodavanje.html', context={'forma':forma, 'greske':greske})
    return render(request, 'kreka1/dodavanje.html', context={'forma':forma})

def radna_oprema(request):

    radnici = Radnik.objects.filter(zaduzena_oprema__isnull=False).distinct().prefetch_related('zaduzena_oprema')
    forma = RadnaOpremaForm()
    if request.method=='POST':
        forma=RadnaOpremaForm(request.POST)
        if forma.is_valid():
            forma.save()
            return redirect('radna_oprema')
        if not forma.is_valid():
            greske = forma.errors
            radnici = Radnik.objects.filter(zaduzena_oprema__isnull=False).distinct().prefetch_related('zaduzena_oprema')
            return render(request, 'kreka1/radna_oprema.html', context={'forma':forma, 'greske':greske, 'radnici':radnici})
    return render(request, 'kreka1/radna_oprema.html', context={'forma':forma,'radnici':radnici})

def dodaj_uputstvo(request):
    forma = UputstvaForm()

    sva_uputstva=Uputstva.objects.all()
    uputstva_podaci = []

    for uputstvo in sva_uputstva:
        primili_ids=uputstvo.primljeno_uputstvo.filter(
            uputstvo_primio=True,
        ).count()
        uputstva_podaci.append(primili_ids)

    if request.method == 'POST':
        forma = UputstvaForm(request.POST)
        if forma.is_valid():
            forma.save()
            return redirect('dodaj_uputstvo')

    return render(request, 'kreka1/dodavanje_uputstva.html', {
        'forma': forma,
        'sva_uputstva': zip(sva_uputstva,uputstva_podaci)
    })

def azuriraj_status_view(request):
    from django.core.management import call_command

    # Poziv management komande
    call_command('azuriraj_status_opreme')

    # Prikaz istekle opreme
    danas = datetime.date.today()
    istekla_oprema = RadnaOprema.objects.filter(status='isteklo')

    return render(request, 'kreka1/azuriraj_status.html', {
        'istekla_oprema': istekla_oprema,
        'danas': danas
    })
def obrisi_zaduzenje_opreme(request,radnik_id):
    radnik = get_object_or_404(RadnaOprema, id=radnik_id)
    radnik.delete()
    # Prikaz istekle opreme
    return redirect('azuriraj_status')
def primljena_uputstva(request):
    forma = PrimljenoUputstvoForm()
    uputstva = Uputstva.objects.all()
    svi_radnici = Radnik.objects.all()

    # Pripremi podatke
    uputstva_podaci = []
    for uputstvo in uputstva:
        primili_ids = uputstvo.primljeno_uputstvo.filter(
            uputstvo_primio=True
        ).values_list('radnik_id', flat=True)

        nije_primilo = svi_radnici.exclude(id__in=primili_ids)

        uputstva_podaci.append({
            'uputstvo': uputstvo,
            'broj_primili': uputstvo.primljeno_uputstvo.filter(uputstvo_primio=True).count(),
            'nije_primilo': nije_primilo
        })

    if request.method=='POST':
        forma=PrimljenoUputstvoForm(request.POST)
        if forma.is_valid():
            forma.save()
            return redirect('primljena_uputstva') 
        if not forma.is_valid():
            greske = forma.errors
            return render(request, 'kreka1/podijeli_uputstvo.html',
                          context={'forma': forma, 'greske': greske, 'uputstva_podaci': uputstva_podaci})
    return render(request, 'kreka1/podijeli_uputstvo.html',context={'forma':forma,'uputstva_podaci': uputstva_podaci})

class PdfDokument:
    """
    Pomoćna klasa za PDF izvještaje.
    - y se samo smanjuje; nova stranica počinje automatski kad nema mjesta
    - font se postavlja prije SVAKOG ispisa (showPage() resetuje font na Helveticu)
    - predugi redovi se lome u više redova
    """
    LIJEVO = 2 * cm
    DESNO = 2 * cm
    VRH = A4[1] - 2 * cm
    DNO = 2 * cm

    def __init__(self, naziv_fajla):
        self.naziv_fajla = naziv_fajla
        self.buffer = io.BytesIO()
        self.p = canvas.Canvas(self.buffer, pagesize=A4)
        self.sirina = A4[0] - self.LIJEVO - self.DESNO
        self.y = self.VRH

    def _osiguraj_mjesto(self, visina):
        if self.y - visina < self.DNO:
            self.p.showPage()
            self.y = self.VRH

    def _pisi(self, tekst, font, velicina, razmak, uvlaka=0):
        x = self.LIJEVO + uvlaka
        redovi = simpleSplit(tekst, font, velicina, self.sirina - uvlaka)
        for red in redovi:
            self._osiguraj_mjesto(razmak)
            self.p.setFont(font, velicina)
            self.p.drawString(x, self.y, red)
            self.y -= razmak

    def naslov(self, tekst):
        self._pisi(tekst, "CustomFont-Bold", 16, 0.9 * cm)
        self.y -= 0.3 * cm

    def sekcija(self, tekst, velicina=12):
        # naslov sekcije ne smije ostati sam na dnu stranice: traži mjesto i za jedan red ispod
        self._osiguraj_mjesto(0.8 * cm + 0.6 * cm)
        self._pisi(tekst, "CustomFont-Bold", velicina, 0.8 * cm)

    def red(self, tekst, uvlaka=0, bold=False):
        self._pisi(tekst, "CustomFont-Bold" if bold else "CustomFont", 10, 0.6 * cm, uvlaka)

    def razmak(self, visina=0.5 * cm):
        self.y -= visina

    def odgovor(self):
        self.p.showPage()
        self.p.save()
        self.buffer.seek(0)
        response = HttpResponse(self.buffer, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{self.naziv_fajla}"'
        return response


def _datum(d):
    return d.strftime('%d.%m.%Y.') if d else 'N/A'


def _mjeseci(rok):
    return f"{rok:g}"  # 48.0 -> "48", 1.5 -> "1.5"


def preuzmi_pdf_radnika(request, radnik_id):
    radnik = get_object_or_404(Radnik, id=radnik_id)
    pdf = PdfDokument(f"radnik_{radnik.radni_broj}.pdf")

    pdf.naslov(f"Podaci o radniku: {radnik.ime} {radnik.prezime}")

    pdf.sekcija("LIČNI PODACI")
    for tekst in [
        f"Ime: {radnik.ime}",
        f"Ime oca: {radnik.ime_oca}",
        f"Prezime: {radnik.prezime}",
        f"Datum rođenja: {_datum(radnik.datum_rodjenja)}",
        f"Adresa: {radnik.adresa or 'N/A'}",
        f"Mjesto stanovanja: {radnik.mjesto_stanovanja or 'N/A'}",
        f"Telefon: {radnik.telefon or 'N/A'}",
        f"Radni broj: {radnik.radni_broj}",
        f"Datum zaposlenja: {_datum(radnik.datum_zaposlenja)}",
    ]:
        pdf.red(tekst)
    pdf.razmak()

    pdf.sekcija("RADNO MJESTO")
    pdf.red(f"Radno mjesto: {radnik.get_radno_mjesto_display()}", bold=True)
    pdf.red(f"Matična smjena: {radnik.get_maticna_smjena_display()}", bold=True)
    pdf.red(f"Status: {radnik.get_status_display()}", bold=True)
    pdf.razmak()

    pdf.sekcija("ISPITI")
    pdf.red(f"Kontrolni ispit: {_datum(radnik.kontrolni_ispit_datum)}")
    pdf.red(f"Stručni ispit: {radnik.get_strucni_ispit_display()} - {_datum(radnik.strucni_ispit_datum)}")
    pdf.red(f"Strojarski ispit: {radnik.get_strojarski_ispit_display()} - {_datum(radnik.strojarski_ispit_datum)}")
    pdf.razmak()

    pdf.sekcija("KVALIFIKACIJE")
    pdf.red(f"Osposobljen za radno mjesto: {radnik.get_osposobljen_za_radno_mjesto_display()}")
    pdf.red(f"Član čete za spašavanje: {radnik.get_clan_cete_za_spasavanje_display()}")
    pdf.razmak()

    pdf.sekcija("STATISTIKA")
    pdf.red(f"Broj disciplinskih prekršaja: {radnik.broj_disciplinskih}")
    pdf.red(f"Broj povreda: {radnik.broj_povreda}")
    pdf.razmak()

    pdf.sekcija("TEHNIČKA UPUTSTVA")
    primljena = radnik.zaduzeni_radnik.select_related('uputstvo')
    for i, primljeno in enumerate(primljena, start=1):
        pdf.red(f"{i}. {primljeno.uputstvo.naziv_uputstva} pod šifrom {primljeno.uputstvo.sifra_uputstva}, "
                f"primio dana {_datum(primljeno.datum_primanja)}")
    if not primljena:
        pdf.red("Radnik nema zaduženih uputstava.")
    pdf.razmak()

    pdf.sekcija("RADNA OPREMA")
    oprema_lista = radnik.zaduzena_oprema.order_by('datum_zaduzenja')
    for i, oprema in enumerate(oprema_lista, start=1):
        pdf.red(f"{i}. {oprema.get_vrsta_opreme_display()}: zadužio {_datum(oprema.datum_zaduzenja)}, "
                f"rok {_mjeseci(oprema.rok_trajanja)} mjeseci, ističe {_datum(oprema.datum_razduzenja)}")
    if not oprema_lista:
        pdf.red("Radnik nema zadužene opreme.")

    return pdf.odgovor()


def istekla_oprema_pdf(request):
    today = datetime.date.today()
    pdf = PdfDokument(f"Istekla_oprema_{today}.pdf")
    pdf.naslov(f"Istekla radna oprema na dan {_datum(today)}")

    # Po datumu, ne po polju status: status se ažurira samo kad se otvori stranica "Provjeri opremu"
    radnici = (Radnik.objects
               .filter(zaduzena_oprema__datum_razduzenja__lt=today)
               .distinct()
               .order_by('prezime', 'ime'))

    for radnik in radnici:
        pdf.sekcija(f"{radnik.ime} {radnik.prezime} (radni broj {radnik.radni_broj})", velicina=13)
        istekla = radnik.zaduzena_oprema.filter(datum_razduzenja__lt=today).order_by('datum_razduzenja')
        for oprema in istekla:
            pdf.red(f"• {oprema.get_vrsta_opreme_display()}: zadužio {_datum(oprema.datum_zaduzenja)}, "
                    f"rok {_mjeseci(oprema.rok_trajanja)} mjeseci, isteklo {_datum(oprema.datum_razduzenja)}",
                    uvlaka=0.5 * cm)
        pdf.razmak()

    if not radnici:
        pdf.red("Nema istekle radne opreme.")

    return pdf.odgovor()


def nepotpisana_uputstva_pdf(request):
    today = datetime.date.today()
    pdf = PdfDokument(f"Nepotpisana_uputstva_{today}.pdf")
    pdf.naslov(f"Nepotpisana uputstva na dan {_datum(today)}")

    radnici = Radnik.objects.order_by('prezime', 'ime')
    uputstva = Uputstva.objects.all()

    for uputstvo in uputstva:
        primili_ids = uputstvo.primljeno_uputstvo.filter(
            uputstvo_primio=True
        ).values_list('radnik_id', flat=True)
        nije_primilo = radnici.exclude(id__in=primili_ids)

        pdf.sekcija(f"{uputstvo.naziv_uputstva} ({uputstvo.sifra_uputstva})", velicina=13)
        for radnik in nije_primilo:
            pdf.red(f"• {radnik.ime} {radnik.prezime}, radni broj {radnik.radni_broj}", uvlaka=0.5 * cm)
        if not nije_primilo:
            pdf.red("Svi radnici su primili ovo uputstvo.", uvlaka=0.5 * cm)
        pdf.razmak()

    if not uputstva:
        pdf.red("Nema unesenih uputstava.")

    return pdf.odgovor()
