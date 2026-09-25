from django.http import HttpResponse
import reportlab
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
import io
import datetime

from django.http import HttpResponse,JsonResponse
from django.shortcuts import render,redirect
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
        "rukovaoc_sarfa": 6,
        "brigadir_dopreme": 3,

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
    radnik = Radnik.objects.get(id=radnik_id)  # Dohvati radnika na osnovu ID-a
    return render(request, 'kreka1/prikaz_pojedinosti.html', context={'radnik': radnik})
def dodavanje(request):

    forma = RadnikForm()
    if request.method=='POST':
        forma=RadnikForm(request.POST)
        if forma.is_valid():
            forma.save()
            return render(request, 'kreka1/dodavanje.html', context={'forma':forma})
        if not forma.is_valid():
            greske = forma.errors
            return render(request, 'kreka1/dodavanje.html', context={'forma':forma, 'greske':greske})
    return render(request, 'kreka1/dodavanje.html', context={'forma':forma})

def radna_oprema(request):

    radnici = Radnik.objects.all()
    forma = RadnaOpremaForm()
    if request.method=='POST':
        forma=RadnaOpremaForm(request.POST)
        if forma.is_valid():
            forma.save()
            forma = RadnaOpremaForm()  # Resetuj formu nakon uspješnog čuvanja  # Refresh podataka
            return render(request, 'kreka1/radna_oprema.html', context={'forma':forma, 'radnici':radnici})
        if not forma.is_valid():
            greske = forma.errors
            radnici = Radnik.objects.all()
            return render(request, 'kreka1/radna_oprema.html', context={'forma':forma, 'greske':greske, 'radnici':radnici})
    return render(request, 'kreka1/radna_oprema.html', context={'forma':forma,'radnici':radnici})
def dodaj_uputstvo(request):
    forma = UputstvaForm()

    sva_uputstva=Uputstva.objects.all()
    uputstva_podaci = []

    for uputstvo in sva_uputstva:
        primili_ids=uputstvo.primljeno_uputstvo.filter(
            uputstvo_primio=True,
        ).count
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
    radnik = RadnaOprema.objects.get(id=radnik_id)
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
            forma=PrimljenoUputstvoForm()
            return render(request, 'kreka1/podijeli_uputstvo.html', context={'forma': forma,
                                                                             'uputstva_podaci': uputstva_podaci})
        if not forma.is_valid():
            greske = forma.errors
            return render(request, 'kreka1/podijeli_uputstvo.html',
                          context={'forma': forma, 'greske': greske, 'uputstva_podaci': uputstva_podaci})
    return render(request, 'kreka1/podijeli_uputstvo.html',context={'forma':forma,'uputstva_podaci': uputstva_podaci})

def preuzmi_pdf_radnika(request, radnik_id):
    radnik = Radnik.objects.get(id=radnik_id)

    # Kreiraj PDF u memoriji
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Naslov
    p.setFont("CustomFont-Bold", 16)
    p.drawString(2 * cm, height - 2 * cm, f"Podaci o radniku: {radnik.ime} {radnik.prezime}")

    # Lični podaci
    y = height - 4 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "LIČNI PODACI")
    y -= 0.8 * cm

    p.setFont("CustomFont", 10)
    podaci = [
        f"Ime: {radnik.ime}",
        f"Ime oca: {radnik.ime_oca}",
        f"Prezime: {radnik.prezime}",
        f"Datum rodjenja: {radnik.datum_rodjenja.strftime('%d.%m.%Y.') if radnik.datum_rodjenja else 'N/A'}",
        f"Adresa: {radnik.adresa or 'N/A'}",
        f"Mjesto stanovanja: {radnik.mjesto_stanovanja or 'N/A'}",
        f"Telefon: {radnik.telefon or 'N/A'}",
        f"Radni broj: {radnik.radni_broj}",
        f"Datum zaposlenja: {radnik.datum_zaposlenja.strftime('%d.%m.%Y.') if radnik.datum_zaposlenja else 'N/A'}",
    ]

    for podatak in podaci:
        p.drawString(2 * cm, y, podatak)
        y -= 0.6 * cm

    # Radno mjesto
    y -= 0.5 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "RADNO MJESTO")
    y -= 0.8 * cm

    p.setFont("CustomFont-Bold", 10)
    p.drawString(2 * cm, y, f"Radno mjesto: {radnik.get_radno_mjesto_display()}")
    y -= 0.6 * cm
    p.drawString(2 * cm, y, f"Maticna smjena: {radnik.get_maticna_smjena_display()}")
    y -= 0.6 * cm
    p.drawString(2 * cm, y, f"Status: {radnik.get_status_display()}")

    # Ispiti
    y -= 1 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "ISPITI")
    y -= 0.8 * cm

    p.setFont("CustomFont", 10)
    ispiti = [
        f"Kontrolni ispit: {radnik.kontrolni_ispit_datum.strftime('%d.%m.%Y.') if radnik.kontrolni_ispit_datum else 'N/A'}",
        f"Strucni ispit: {radnik.strucni_ispit} - {radnik.strucni_ispit_datum.strftime('%d.%m.%Y.') if radnik.strucni_ispit_datum else 'N/A'}",
        f"Strojarski ispit: {radnik.strojarski_ispit} - {radnik.strojarski_ispit_datum.strftime('%d.%m.%Y.') if radnik.strojarski_ispit_datum else 'N/A'}",
    ]

    for ispit in ispiti:
        p.drawString(2 * cm, y, ispit)
        y -= 0.6 * cm

    # Kvalifikacije
    y -= 0.5 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "KVALIFIKACIJE")
    y -= 0.8 * cm

    p.setFont("CustomFont", 10)
    p.drawString(2 * cm, y, f"Osposobljen za radno mjesto: {radnik.osposobljen_za_radno_mjesto}")
    y -= 0.6 * cm
    p.drawString(2 * cm, y, f"Član cete za spasavanje: {radnik.clan_cete_za_spasavanje}")

    # Statistika
    y -= 1 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "STATISTIKA")
    y -= 0.8 * cm

    p.setFont("CustomFont", 10)
    p.drawString(2 * cm, y, f"Broj disciplinskih prekršaja: {radnik.broj_disciplinskih}")
    y -= 0.6 * cm
    p.drawString(2 * cm, y, f"Broj povreda: {radnik.broj_povreda}")

    # Tehnička uputstva
    y -= 1 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "TEHNIČKA UPUTSTVA")
    y -= 0.8 * cm
    counter=1
    for primljeno in radnik.zaduzeni_radnik.all():
        p.setFont("CustomFont", 10)
        p.drawString(2 * cm, y, f"{counter}. {primljeno.uputstvo.naziv_uputstva} pod šifrom "
                                f"{primljeno.uputstvo.sifra_uputstva} primio dana {primljeno.datum_primanja.strftime('%d.%m.%Y.')}")
        y -= 0.6 * cm
        counter+=1

        # Radna oprema
    y -= 1 * cm
    p.setFont("CustomFont-Bold", 12)
    p.drawString(2 * cm, y, "RADNA OPREMA")
    y -= 0.8 * cm
    counter = 1
    for oprema in radnik.zaduzena_oprema.all():
        p.setFont("CustomFont", 10)
        p.drawString(2 * cm, y, f"{counter}. {oprema.get_vrsta_opreme_display()} zadužio je {oprema.datum_zaduzenja.strftime('%d.%m.%Y.')} ")
        y -= 0.6 * cm
        counter += 1

    # Završi PDF
    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="radnik_{radnik.radni_broj}.pdf"'

    return response

def istekla_oprema_pdf(request):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    radnici = Radnik.objects.all()
    today=datetime.datetime.today()
    for radnik in radnici:
        istekla_oprema = radnik.zaduzena_oprema.filter(status='isteklo')

        # Preskoči radnike bez istekle opreme
        if not istekla_oprema.exists():
            continue

        # Naslov
        p.setFont("CustomFont-Bold", 16)
        p.drawString(2 * cm, height - 2 * cm, f"Podaci o radniku: {radnik.ime} {radnik.prezime}")

        # Početna pozicija za opremu
        y = height - 3 * cm
        p.setFont("CustomFont", 11)

        for oprema in istekla_oprema:
            p.drawString(2 * cm, y,
                         f"♕ {oprema.get_vrsta_opreme_display()}. Zadužio je dana {oprema.datum_zaduzenja.strftime('%d.%m.%Y.')} "
                         f"sa rokom trajanja {oprema.rok_trajanja} mjeseci. "
                         f"Isteklo dana {oprema.datum_razduzenja.strftime('%d.%m.%Y.')}")
            y -= 0.6 * cm

            # Proveri da li treba nova stranica
            if y < 2 * cm:
                p.showPage()
                y = height - 2 * cm

        # Nova stranica za sledećeg radnika
        p.showPage()

    # Završi PDF
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="istekla oprema {today.date()}.pdf"'
    return response

def nepotpisana_uputstva_pdf(request):
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    nije_primilo = []
    radnici = Radnik.objects.all()
    uputstva = Uputstva.objects.all()
    today = datetime.datetime.today()

    # Inicijalizacija vrednosti za y pre bilo kakve upotrebe
    y = height - 3 * cm
    uputstva_podaci = []
    for uputstvo in uputstva:
        # Naslov
        p.setFont("CustomFont-Bold", 16)
        p.drawString(2 * cm, height - 2 * cm, f"Podaci o uputstvu: {uputstvo.naziv_uputstva} {uputstvo.sifra_uputstva}")

        # Početna pozicija za opremu
        y = height - 3 * cm
        p.setFont("CustomFont", 11)
        primili_ids = uputstvo.primljeno_uputstvo.filter(
            uputstvo_primio=True
        ).values_list('radnik_id', flat=True)
        nije_primilo=radnici.exclude(id__in=primili_ids)
        for radnik in nije_primilo:
            p.drawString(2 * cm, y,
                         f"♕ {radnik.ime} {radnik.prezime} pod brojem {radnik.radni_broj}")
            y -= 0.6 * cm
        # Proveri da li treba nova stranica
        if y < 2 * cm:
            p.showPage()
            y = height - 2 * cm

        # Nova stranica za sledećeg radnika
        p.showPage()
        # Resetovanje y pozicije za novu stranicu
        y = height - 3 * cm

    # Završi PDF
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="Nepotpisana_uputstva_{today.date()}.pdf"'
    )
    return response