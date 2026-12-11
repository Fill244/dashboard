from datetime import timedelta
from time import perf_counter
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from django.contrib import messages
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import SiteForm, TaskForm
from .models import Site, Task, Check

def home(request):
    sites = Site.objects.all()
    tasks = Task.objects.select_related('site')
    checks = Check.objects.select_related('site')[:8]
    avg = Check.objects.filter(is_up=True, checked_at__gte=timezone.now()-timedelta(days=30)).aggregate(v=Avg('response_ms'))['v']
    return render(request,'dashboard/home.html',{'sites':sites,'tasks':tasks.filter(state='open')[:5],'checks':checks,'site_count':sites.count(),'up_count':sites.filter(status='up').count(),'open_count':tasks.filter(state='open').count(),'avg_response':round(avg) if avg else None,'page':'Обзор'})

def sites(request):
    qs=Site.objects.all()
    q=request.GET.get('q','').strip(); status=request.GET.get('status','')
    if q: qs=qs.filter(Q(name__icontains=q)|Q(domain__icontains=q)|Q(client_name__icontains=q))
    if status in dict(Site.STATUS): qs=qs.filter(status=status)
    return render(request,'dashboard/sites.html',{'sites':qs,'q':q,'status':status,'form':SiteForm(),'page':'Сайты'})

def site_create(request):
    form=SiteForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        obj=form.save(); messages.success(request,'Сайт добавлен. Можно запустить первую проверку.'); return redirect('site_detail',pk=obj.pk)
    return render(request,'dashboard/form.html',{'form':form,'title':'Добавить сайт','back':'/sites/','page':'Новый сайт'})

def site_detail(request,pk):
    site=get_object_or_404(Site,pk=pk)
    return render(request,'dashboard/site_detail.html',{'site':site,'checks':site.checks.all()[:20],'tasks':site.tasks.all(),'page':site.name})

def site_edit(request,pk):
    site=get_object_or_404(Site,pk=pk); form=SiteForm(request.POST or None,instance=site)
    if request.method=='POST' and form.is_valid(): form.save(); messages.success(request,'Изменения сохранены.'); return redirect('site_detail',pk=pk)
    return render(request,'dashboard/form.html',{'form':form,'title':'Редактировать сайт','back':f'/sites/{pk}/','page':'Редактирование'})

def site_delete(request,pk):
    site=get_object_or_404(Site,pk=pk)
    if request.method=='POST': site.delete(); messages.success(request,'Сайт и связанные с ним задачи удалены.'); return redirect('sites')
    return render(request,'dashboard/confirm.html',{'object':site,'page':'Удаление сайта'})

def check_site(request,pk):
    site=get_object_or_404(Site,pk=pk)
    if request.method=='POST':
        start=perf_counter(); code=None; detail=''; up=False
        try:
            req=Request(site.domain,headers={'User-Agent':'Atelier-Monitor/1.0'},method='GET')
            with urlopen(req,timeout=8) as response: code=response.status; up=200<=code<400; detail=f'HTTP {code}'
        except HTTPError as exc: code=exc.code; detail=f'HTTP {code}'; up=200<=code<400
        except (URLError,TimeoutError,ValueError) as exc: detail=str(getattr(exc,'reason',exc))[:180]
        ms=max(1,int((perf_counter()-start)*1000)); site.status='up' if up else 'down'; site.last_checked=timezone.now(); site.response_ms=ms; site.save()
        Check.objects.create(site=site,status_code=code,response_ms=ms,is_up=up,detail=detail)
        messages.success(request,f'Проверка завершена: {detail} · {ms} мс' if up else f'Сайт не ответил: {detail}')
    return redirect('site_detail',pk=pk)

def tasks(request):
    qs=Task.objects.select_related('site'); state=request.GET.get('state','open'); q=request.GET.get('q','').strip()
    if state in ('open','done'): qs=qs.filter(state=state)
    if q: qs=qs.filter(Q(title__icontains=q)|Q(site__name__icontains=q))
    return render(request,'dashboard/tasks.html',{'tasks':qs,'state':state,'q':q,'page':'Задачи'})

def task_create(request):
    form=TaskForm(request.POST or None)
    if request.method=='POST' and form.is_valid(): form.save(); messages.success(request,'Задача создана.'); return redirect('tasks')
    return render(request,'dashboard/form.html',{'form':form,'title':'Новая задача','back':'/tasks/','page':'Новая задача'})

def task_edit(request,pk):
    task=get_object_or_404(Task,pk=pk); form=TaskForm(request.POST or None,instance=task)
    if request.method=='POST' and form.is_valid(): form.save(); messages.success(request,'Задача обновлена.'); return redirect('tasks')
    return render(request,'dashboard/form.html',{'form':form,'title':'Редактировать задачу','back':'/tasks/','page':'Редактирование'})

def task_toggle(request,pk):
    task=get_object_or_404(Task,pk=pk)
    if request.method=='POST': task.state='done' if task.state=='open' else 'open'; task.save(update_fields=['state'])
    return redirect(request.META.get('HTTP_REFERER','/tasks/'))

def task_delete(request,pk):
    task=get_object_or_404(Task,pk=pk)
    if request.method=='POST': task.delete(); messages.success(request,'Задача удалена.'); return redirect('tasks')
    return render(request,'dashboard/confirm.html',{'object':task,'page':'Удаление задачи'})

def security(request):
    return render(request,'dashboard/security.html',{'sites':Site.objects.all(),'page':'Безопасность'})

def client(request):
    site=Site.objects.filter(status='up').first() or Site.objects.first()
    return render(request,'dashboard/client.html',{'site':site,'page':'Публичный статус'})
