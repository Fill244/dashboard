from django.core.management.base import BaseCommand
from dashboard.models import Site, Task
class Command(BaseCommand):
    help = 'Добавляет демонстрационные сайты и задачи, если база пуста.'
    def handle(self, *args, **options):
        if Site.objects.exists():
            self.stdout.write('Данные уже существуют; заполнение пропущено.')
            return
        data=[('Northstar Studio','https://example.com','northstar.design'),('Мята и мёд','https://example.org','mint-honey.ru'),('Forma Architecture','https://example.net','forma.archi'),('Volna Journal','https://www.iana.org','volna.media')]
        sites=[Site.objects.create(name=n,domain=u,client_name=c) for n,u,c in data]
        for site,title,priority in [(sites[0],'Согласовать главную страницу','normal'),(sites[1],'Обновить контакты в футере','normal'),(sites[2],'Продлить SSL-сертификат','high'),(sites[2],'Проверить ошибку 502','high')]: Task.objects.create(site=site,title=title,priority=priority)
        self.stdout.write(self.style.SUCCESS('Добавлены демонстрационные сайты и задачи.'))
