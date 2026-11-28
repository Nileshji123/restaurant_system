import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from orders.models import Order



def _build_order_entries():
    orders = Order.objects.order_by("-created_at")
    entries = []
    for ord_obj in orders:
        try:
            items = json.loads(ord_obj.items_json)
        except Exception:
            items = []
        entries.append({
            "order": ord_obj,
            "items": items,
        })
    return entries


def home(request):
    recent_orders = Order.objects.order_by("-created_at")[:5]
    return render(request, "home.html", {"recent_orders": recent_orders})


@login_required(login_url="login")
def kitchen_counter(request):
    entries = _build_order_entries()
    return render(request, "kitchen_display.html", {"parsed_orders": entries})


@login_required(login_url="login")
def account_display(request):
    entries = _build_order_entries()
    total_revenue = sum(float(e["order"].total_amount or 0) for e in entries)
    total_orders_count = len(entries)
    return render(
        request,
        "account.html",
        {
            "parsed_orders": entries,
            "total_revenue": round(total_revenue, 2),
            "total_orders_count": total_orders_count,
        },
    )