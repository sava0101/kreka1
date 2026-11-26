from django.core.management.base import BaseCommand
from django.utils import timezone

import datetime
import openpyxl

class Command(BaseCommand):
    help = 'Ažurira status radne opreme'

    def handle(self, *args, **options):
        import openpyxl
        from kreka2.models import Radnik

        wb = openpyxl.load_workbook(r"C:/Users/Elma/Desktop/test_radnici_mramor_20.xlsx")

        ws = wb.active

        for row in ws.iter_rows(min_row=2, values_only=True):
            (
                ime,
                ime_oca,
                prezime,
                datum_rodjenja,
                adresa,
                mjesto_stanovanja,
                telefon,
                radni_broj,
                datum_zaposlenja,
                radno_mjesto,
                maticna_smjena,
                status,
                kontrolni_ispit_datum,
                strucni_ispit,
                strucni_ispit_datum,
                strojarski_ispit,
                strojarski_ispit_datum,
                osposobljen_za_radno_mjesto,
                clan_cete_za_spasavanje,
                broj_disciplinskih,
                broj_povreda,
            ) = row

            Radnik.objects.create(
                ime=ime,
                ime_oca=ime_oca,
                prezime=prezime,
                datum_rodjenja=datum_rodjenja,
                adresa=adresa,
                mjesto_stanovanja=mjesto_stanovanja,
                telefon=telefon,
                radni_broj=radni_broj,
                datum_zaposlenja=datum_zaposlenja,
                radno_mjesto=radno_mjesto,
                maticna_smjena=maticna_smjena,
                status=status,
                kontrolni_ispit_datum=kontrolni_ispit_datum,
                strucni_ispit=strucni_ispit,
                strucni_ispit_datum=strucni_ispit_datum,
                strojarski_ispit=strojarski_ispit,
                strojarski_ispit_datum=strojarski_ispit_datum,
                osposobljen_za_radno_mjesto=osposobljen_za_radno_mjesto,
                clan_cete_za_spasavanje=clan_cete_za_spasavanje,
                broj_disciplinskih=broj_disciplinskih,
                broj_povreda=broj_povreda,
            )