import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

from .models import Category, Transaction
from .forms import CategoryForm, TransactionForm, RegisterForm
def home(request):
    return render(request, 'finance/home.html')




# ------------------ REGISTRATION ------------------

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'finance/register.html', {'form': form})


# ------------------ DASHBOARD ------------------

@login_required
def dashboard(request):
    qs = Transaction.objects.filter(user=request.user)

    income = sum(t.amount for t in qs if t.category and t.category.type == 'income')
    expense = sum(t.amount for t in qs if t.category and t.category.type == 'expense')

    recent = qs.order_by('-date')[:5]

    return render(request, 'finance/dashboard.html', {
        'income': income,
        'expense': expense,
        'recent': recent
    })


# ------------------ CATEGORY CRUD ------------------

class CategoryList(LoginRequiredMixin, ListView):
    model = Category
    template_name = 'finance/category_list.html'

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)


class CategoryCreate(LoginRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'finance/category_form.html'
    success_url = reverse_lazy('category_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class CategoryUpdate(LoginRequiredMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = 'finance/category_form.html'
    success_url = reverse_lazy('category_list')


class CategoryDelete(LoginRequiredMixin, DeleteView):
    model = Category
    template_name = 'finance/confirm_delete.html'
    success_url = reverse_lazy('category_list')


# ------------------ TRANSACTION CRUD ------------------

class TransactionList(LoginRequiredMixin, ListView):
    model = Transaction
    template_name = 'finance/transaction_list.html'

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user).order_by('-date')

        month = self.request.GET.get('month')
        year = self.request.GET.get('year')

        if month and year:
            qs = qs.filter(date__month=month, date__year=year)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        qs = self.get_queryset()

        categories = {}
        for t in qs:
            if t.category and t.category.type == 'expense':
                categories.setdefault(t.category.name, 0)
                categories[t.category.name] += float(t.amount)

        daily = {}
        for t in qs:
            if t.category and t.category.type == 'expense':
                daily.setdefault(str(t.date), 0)
                daily[str(t.date)] += float(t.amount)

        ctx['months'] = range(1, 13)
        ctx['years'] = range(2020, 2035)

        ctx['chart_data'] = {
            'labels': list(categories.keys()),
            'values': list(categories.values()),
            'dates': list(daily.keys()),
            'daily_expenses': list(daily.values()),
        }

        return ctx


class TransactionCreate(LoginRequiredMixin, CreateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'finance/transaction_form.html'
    success_url = reverse_lazy('transaction_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class TransactionUpdate(LoginRequiredMixin, UpdateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'finance/transaction_form.html'
    success_url = reverse_lazy('transaction_list')


class TransactionDelete(LoginRequiredMixin, DeleteView):
    model = Transaction
    template_name = 'finance/confirm_delete.html'
    success_url = reverse_lazy('transaction_list')


# ------------------ EXPORT CSV ------------------

@login_required
def export_transactions_csv(request):
    qs = Transaction.objects.filter(user=request.user).order_by('-date')

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = "attachment; filename=transactions.csv"

    writer = csv.writer(response)
    writer.writerow(["Дата", "Категория", "Тип", "Сумма", "Комментарий"])

    for t in qs:
        writer.writerow([
            t.date,
            t.category.name if t.category else "",
            t.category.get_type_display() if t.category else "",
            t.amount,
            t.note
        ])

    return response


# ------------------ EXPORT PDF ------------------

@login_required
def export_transactions_pdf(request):
    qs = Transaction.objects.filter(user=request.user).order_by('-date')

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=transactions.pdf"

    pdf = canvas.Canvas(response, pagesize=letter)
    y = 800
    pdf.setFont("Helvetica", 10)

    pdf.drawString(50, 820, "Отчёт по транзакциям")

    for t in qs:
        pdf.drawString(50, y, f"{t.date} | {t.category} | {t.amount} | {t.note}")
        y -= 20
        if y < 40:
            pdf.showPage()
            pdf.setFont("Helvetica", 10)
            y = 800

    pdf.save()
    return response
