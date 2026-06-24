from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, UpdateView, DeleteView

TASKS_PER_PAGE = 50

from .models import Task, Category
from .forms import TaskForm, CategoryForm


@login_required
def dashboard(request):
    tasks = Task.objects.filter(user=request.user)

    status = request.GET.get('status', 'all')
    priority = request.GET.get('priority', 'all')
    category_id = request.GET.get('category', 'all')
    search = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'due_date')

    if status == 'pending':
        tasks = tasks.filter(completed=False)
    elif status == 'completed':
        tasks = tasks.filter(completed=True)
    elif status == 'overdue':
        tasks = tasks.filter(completed=False, due_date__lt=timezone.localdate())

    if priority in ('L', 'M', 'H'):
        tasks = tasks.filter(priority=priority)

    if category_id != 'all':
        tasks = tasks.filter(category_id=category_id)

    if search:
        tasks = tasks.filter(Q(title__icontains=search) | Q(description__icontains=search))

    sort_map = {
        'due_date': ['completed', 'due_date'],
        'priority': ['completed', '-priority'],
        'created': ['-created_at'],
        'title': ['title'],
    }
    tasks = tasks.order_by(*sort_map.get(sort, ['completed', 'due_date']))

    all_tasks = Task.objects.filter(user=request.user)
    stats = {
        'total': all_tasks.count(),
        'pending': all_tasks.filter(completed=False).count(),
        'completed': all_tasks.filter(completed=True).count(),
        'overdue': all_tasks.filter(completed=False, due_date__lt=timezone.localdate()).count(),
    }

    paginator = Paginator(tasks, TASKS_PER_PAGE)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    context = {
        'tasks': page_obj,
        'page_obj': page_obj,
        'paginator': paginator,
        'categories': Category.objects.filter(user=request.user),
        'stats': stats,
        'current_status': status,
        'current_priority': priority,
        'current_category': category_id,
        'search': search,
        'current_sort': sort,
    }
    return render(request, 'tasks/dashboard.html', context)


@login_required
def toggle_complete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.http import JsonResponse
        return JsonResponse({'completed': task.completed, 'id': task.id})
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('dashboard')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Task created.')
        return super().form_valid(form)


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('dashboard')

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, 'Task updated.')
        return super().form_valid(form)


class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('dashboard')

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Task deleted.')
        return super().form_valid(form)


@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category added.')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'tasks/category_list.html', {'categories': categories, 'form': form})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    category.delete()
    messages.success(request, 'Category deleted.')
    return redirect('category_list')
