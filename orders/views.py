import json
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import FoodItem, Order


def login_view(request):
    if request.user.is_authenticated:
        next_url = request.GET.get("next") or "farmer_dashboard"
        return redirect(next_url)

    error_msg = ""
    next_url = request.GET.get("next") or request.POST.get("next") or ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("farmer_dashboard")
        error_msg = "गलत यूज़रनेम या पासवर्ड। कृपया दोबारा कोशिश करें।"

    return render(
        request,
        "login.html",
        {
            "error_msg": error_msg,
            "next": next_url,
        },
    )


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")


def show_menu(request):
    selected_category = request.GET.get("category")
    search_query = request.GET.get("q", "").strip()
    veg_only = request.GET.get("veg")

    items = FoodItem.objects.all()

    if selected_category and selected_category != "All":
        items = items.filter(category=selected_category)

    if search_query:
        items = items.filter(name__icontains=search_query)

    if veg_only == "on":
        items = items.filter(food_type__iexact="veg")

    return render(
        request,
        "menu_page.html",
        {
            "items": items,
            "selected_category": selected_category,
            "search_query": search_query,
            "veg_filter": veg_only,
        },
    )


@login_required(login_url="login")
def add_food(request):
    if request.method == "POST":
        action = request.POST.get("action", "add")

        if action == "delete":
            item_id = request.POST.get("item_id")
            if item_id:
                FoodItem.objects.filter(id=item_id).delete()
            return redirect("add_food")

        food_name = (request.POST.get("name") or "").strip()
        raw_price = request.POST.get("price")
        food_category = (request.POST.get("category") or "Snacks").strip()
        food_type = (request.POST.get("food_type") or "veg").strip()
        food_quanitity = (request.POST.get("food_quanitity") or "Full").strip()

        if food_quanitity in ("Other", "other"):
            food_quanitity = (request.POST.get("custom_qty") or "").strip() or "Other"

        food_img = request.FILES.get("image")

        try:
            food_price = float(raw_price)
        except (TypeError, ValueError):
            food_price = 0.0

        if food_name and food_price > 0:
            FoodItem.objects.create(
                name=food_name,
                price=round(food_price, 2),
                category=food_category,
                food_type=food_type,
                food_quanitity=food_quanitity,
                img=food_img,
            )
        return redirect("add_food")

    items = FoodItem.objects.all()
    return render(request, "add_food.html", {"items": items})


def item(request, item_id=None):
    if item_id is not None:
        food = get_object_or_404(FoodItem, id=item_id)
    else:
        food = FoodItem.objects.first()
    return render(request, "item.html", {"food": food})


def order(request):
    error_msg = ""

    if request.method == "POST":
        items_raw = request.POST.get("items_json", "{}")

        try:
            items_data = json.loads(items_raw)
        except Exception:
            items_data = {}

        # dict या list दोनों में से आइटम निकालकर ID-आधारित dict में साफ करना
        rows = list(items_data.values()) if isinstance(items_data, dict) else (items_data if isinstance(items_data, list) else [])

        computed_total = 0.0
        clean_items = {}

        for idx, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                continue
            try:
                qty = float(row.get("qty", 0) or 0)
                price = float(row.get("price", 0) or 0)
            except (TypeError, ValueError):
                continue

            if qty > 0 and price >= 0:
                computed_total += qty * price
                item_key = str(row.get("id") or idx)
                clean_items[item_key] = {
                    "id": row.get("id"),
                    "name": str(row.get("name", "")).strip(),
                    "price": round(price, 2),
                    "qty": qty,
                    "food_quanitity": str(row.get("food_quanitity", "Full")).strip() or "Full",
                    "spice": row.get("spice", 0),
                }

        if clean_items and computed_total > 0:
            Order.objects.create(
                items_json=json.dumps(clean_items, ensure_ascii=False),
                total_amount=round(computed_total, 2),
                upi_id="sankadiyan@oksbi",
                status="Sent to Kitchen",
            )
            return redirect("farmer_dashboard")

        error_msg = "ऑर्डर में आइटम या अमाउंट नहीं मिला। पहले मेन्यू से आइटम चुनें।"

    return render(
        request,
        "order.html",
        {
            "upi_id": "sankadiyan@oksbi",
            "payee_name": "Nilesh Sankadiya",
            "error_msg": error_msg,
        },
    )


@login_required(login_url="login")
def farmer_dashboard(request):
    orders = Order.objects.order_by("-created_at")
    parsed_orders = []

    for ord_obj in orders:
        try:
            raw_parsed = json.loads(ord_obj.items_json)
        except Exception:
            raw_parsed = {}

        if isinstance(raw_parsed, dict):
            parsed_items = list(raw_parsed.values())
        elif isinstance(raw_parsed, list):
            parsed_items = raw_parsed
        else:
            parsed_items = []

        parsed_orders.append({
            "order": ord_obj,
            "items": parsed_items,
        })

    return render(request, "farmer_dashboard.html", {"parsed_orders": parsed_orders})