from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from .models import Transaction
from .forms import TransactionForm
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import JsonResponse
import datetime
from django.db.models.functions import TruncMonth


def home(request):
    return HttpResponse("This is home page!")


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "signup.html", {"form": form})


@login_required
def transactions_list(request):
    transactions = Transaction.objects.filter(wlasciciel=request.user)
    return render(request, "transactions_list.html", {"transactions": transactions})


@login_required
def transaction_detail(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, wlasciciel=request.user)
    return render(request, "transaction_detail.html", {"transaction": transaction})


@login_required
def transaction_create(request):
    if request.method == "POST":
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.wlasciciel = request.user  # przypisanie właściciela transakcji
            transaction.save()
            return redirect("transactions_list")
    else:
        form = TransactionForm()
    return render(request, "transaction_form.html", {"form": form})


@login_required
def transaction_edit(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, wlasciciel=request.user)
    if request.method == "POST":
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            return redirect("transactions_list")
    else:
        form = TransactionForm(instance=transaction)
    return render(
        request, "transaction_edit.html", {"form": form, "transaction": transaction}
    )


@login_required
def transaction_delete(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, wlasciciel=request.user)
    if request.method == "POST":
        transaction.delete()
        return redirect("transactions_list")
    return render(
        request, "transaction_confirm_delete.html", {"transaction": transaction}
    )


@login_required
def transaction_dashboard(request):
    suma_przychodow = (
        Transaction.objects.filter(typ="income").aggregate(Sum("kwota"))["kwota__sum"]
        or 0
    )
    suma_wydatkow = (
        Transaction.objects.filter(typ="expense").aggregate(Sum("kwota"))["kwota__sum"]
        or 0
    )

    saldo = suma_przychodow - suma_wydatkow

    transactions = Transaction.objects.filter(wlasciciel=request.user).order_by("-data")

    return render(
        request,
        "dashboard.html",  # <- musisz stworzyć ten plik w templates
        {
            "suma_przychodow": suma_przychodow,
            "suma_wydatkow": suma_wydatkow,
            "saldo": saldo,
            "transactions": transactions,
        },
    )


# upewnienie się ze uzytkownik jest zalogowany
@login_required
def transaction_delete_ajax(request, pk):
    if request.method == "POST":
        transaction = get_object_or_404(Transaction, pk=pk, wlasciciel=request.user)
        transaction.delete()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False})


@login_required
def api_summary_monthly(request):
    user = request.user

    # pobieranie transakcji z ostatnich 12 msc
    now = datetime.date.today()
    year_ago = now - datetime.timedelta(days=365)

    transactions = (
        Transaction.objects.filter(wlasciciel=user, data__gte=year_ago)
        .annotate(month=TruncMonth("data"))
        .values("month", "typ")
        .annotate(total=Sum("kwota"))
        .order_by("month")
    )

    from collections import defaultdict
    from django.utils.dateformat import DateFormat

    summary = defaultdict(lambda: {"income": 0, "expense": 0})
    for row in transactions:
        month_label = DateFormat(row["month"]).format("Y-m")
        summary[month_label][row["typ"]] = float(row["total"])

    # Uporządkuj dane na potrzeby Chart.js
    labels = sorted(summary.keys())
    income = [summary[month]["income"] for month in labels]
    expense = [summary[month]["expense"] for month in labels]

    return JsonResponse(
        {
            "labels": labels,
            "income": income,
            "expense": expense,
        }
    )
