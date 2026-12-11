from django.db import models
from django.utils import timezone

class Site(models.Model):
    STATUS = [('unknown','Не проверен'),('up','Работает'),('down','Недоступен'),('error','Ошибка проверки')]
    name = models.CharField('Название проекта', max_length=120)
    domain = models.URLField('Адрес сайта', max_length=300, unique=True)
    hosting = models.CharField('Хостинг', max_length=120, blank=True)
    client_name = models.CharField('Клиент', max_length=120, blank=True)
    notes = models.TextField('Заметки', blank=True)
    status = models.CharField(max_length=12, choices=STATUS, default='unknown')
    last_checked = models.DateTimeField(null=True, blank=True)
    response_ms = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Task(models.Model):
    PRIORITY = [('low','Низкий'),('normal','Обычный'),('high','Высокий')]
    STATE = [('open','Открыта'),('done','Завершена')]
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='tasks', verbose_name='Сайт')
    title = models.CharField('Название задачи', max_length=180)
    description = models.TextField('Описание', blank=True)
    priority = models.CharField('Приоритет', max_length=10, choices=PRIORITY, default='normal')
    state = models.CharField('Статус', max_length=10, choices=STATE, default='open')
    due_date = models.DateField('Срок', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ['state', 'due_date', '-created_at']

class Check(models.Model):
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='checks')
    status_code = models.PositiveSmallIntegerField(null=True, blank=True)
    response_ms = models.PositiveIntegerField(null=True, blank=True)
    is_up = models.BooleanField(default=False)
    detail = models.CharField(max_length=200, blank=True)
    checked_at = models.DateTimeField(default=timezone.now)
