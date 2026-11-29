from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.core.management import call_command
from django.http import HttpResponse

from kitchen_counter.views import kitchen_counter, home, account_display
from orders.views import (
    login_view,
    logout_view,
    add_food,
    show_menu,
    item,
    order,
    farmer_dashboard,
)


def run_migrations_once(request):
    call_command("migrate", interactive=False)
    return HttpResponse("Migrations applied successfully!")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("kitchen_display/", kitchen_counter, name="kitchen_display"),
    path("account/", account_display, name="account"),
    path("add_food/", add_food, name="add_food"),
    path("menu_page/", show_menu, name="menu_page"),
    path("item/", item, name="item_default"),
    path("item/<int:item_id>/", item, name="item"),
    path("order/", order, name="order"),
    path("farmer_dashboard/", farmer_dashboard, name="farmer_dashboard"),
    path("run-migrate-now-99/", run_migrations_once),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)