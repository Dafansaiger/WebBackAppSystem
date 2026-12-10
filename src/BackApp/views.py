from django.shortcuts import render
from .forms import FormFind, FormDeviceConnections, FormReboot
from .models import BackAppTransaction
from django.db.models import Q

# ЗАГЛУШКА со связями устройств — замени на запросы к models.py, когда появится модель.
DEVICES_CONNECTIONS = {
    "Компьютер-1": ["Коммутатор-1", "Принтер-1"],
    "Компьютер-2": ["Коммутатор-1"],
    "Коммутатор-1": ["Компьютер-1", "Компьютер-2", "Сервер-1"],
    "Сервер-1": ["Коммутатор-1"],
}


def home(request):
    return render(request, "BackApp/BackApp/Home.html")


def Graph(request):
    context = {
        "form": FormFind(),
        "device_form": FormDeviceConnections(),
    }

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "find_name":
            form = FormFind(request.POST)
            context["form"] = form
            if form.is_valid():
                context["name"] = form.cleaned_data["name"]

        elif action == "device_connections":
            device_form = FormDeviceConnections(request.POST)
            context["device_form"] = device_form
            if device_form.is_valid():
                device = device_form.cleaned_data["device"]
                context["selected_device"] = device
                context["connected_devices"] = BackAppTransaction.objects.filter(Q(FromDevice__Name=device)|Q(ToDevice__Name=device)).values_list('FromDevice__Name','ToDevice__Name')

        elif action == "all_connections":
            seen = set()
            pairs = []
            for device, links in DEVICES_CONNECTIONS.items():
                for other in links:
                    pair = tuple(sorted((device, other)))
                    if pair not in seen:
                        seen.add(pair)
                        pairs.append((device, other))
            context["all_connections"] = pairs

    return render(request, "BackApp/BackApp/Graph.html", context)

def BackApp(request):

    context = {"formreboot": FormReboot(),
               "device_form": FormDeviceConnections()}
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reboot":
            form = FormReboot(request.POST)
            context["formreboot"] = form

            if form.is_valid():
                context["Found_devices"] = ""

        

    return render(request, "BackApp/BackApp/BackApp.html",context)