from django.core.management.base import BaseCommand
from django.utils import timezone
from kreka1.models import RadnaOprema
import datetime

class Command(BaseCommand):
    help = 'Ažurira status radne opreme'

    def handle(self, *args, **options):
        danas = datetime.date.today()

        # Provjera opreme sa isteklim datumom razduženja
        istekla = RadnaOprema.objects.filter(datum_razduzenja__lt=danas, status='nije_isteklo')
        count_razduzenje = istekla.update(status='isteklo')

        self.stdout.write(f'Na ukupno {count_razduzenje} komada radne '
                          f'opreme je istekao rok trajanja.')
