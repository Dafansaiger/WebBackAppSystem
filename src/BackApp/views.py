from django.shortcuts import render
from .forms import FormDeviceConnections, FormReboot, FormFolderSettings, FormBackup
from .models import BackAppTransaction, BackAppDevice, BackAppFoundDevices, BackAppSelectedForders
from django.db.models import Q
import os
import tkinter as tk
from tkinter import filedialog
from django.http import JsonResponse


# ЗАГЛУШКА со связями устройств — замени на запросы к models.py, когда появится модель.
DEVICES_CONNECTIONS = {
    "Компьютер-1": ["Коммутатор-1", "Принтер-1"],
    "Компьютер-2": ["Коммутатор-1"],
    "Коммутатор-1": ["Компьютер-1", "Компьютер-2", "Сервер-1"],
    "Сервер-1": ["Коммутатор-1"],
}

def browse_folder(request):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    root.focus_force()

    folder_path = filedialog.askdirectory(parent=root, title="Выберите папку")
    root.destroy()

    abs_path = os.path.abspath(os.path.normpath(folder_path)) if folder_path else ""
    return JsonResponse({"path": abs_path})


def home(request):
    folder_form = FormFolderSettings(initial={
        "main_folder": request.session.get("main_folder", ""),
        "archive_folder": request.session.get("archive_folder", ""),
    })

    if request.method == "POST" and request.POST.get("action") == "save_folders":
        folder_form = FormFolderSettings(request.POST)
        if folder_form.is_valid():
            request.session["main_folder"] = folder_form.cleaned_data["main_folder"]
            request.session["archive_folder"] = folder_form.cleaned_data["archive_folder"]
            saved = False

            BackAppSelectedForders.objects.update_or_create(
                MainFolder=folder_form.cleaned_data["main_folder"],
                ArchiveFolder=folder_form.cleaned_data["archive_folder"]
            )

            folders  = BackAppSelectedForders.objects.order_by("-Date","-id").first()

            if ((folders.MainFolder == folder_form.cleaned_data["main_folder"]) & (folders.ArchiveFolder == folder_form.cleaned_data["archive_folder"])):
                saved = True
            else:
                saved = False

        return render(request, "BackApp/BackApp/Home.html", {
            "folder_form": folder_form,
            "saved": saved
        })
    return render(request, "BackApp/BackApp/Home.html", {
        "folder_form": folder_form
    })


def Graph(request):
    context = {
        "device_form": FormDeviceConnections()
    }

    if request.method == "POST":
        action = request.POST.get("action")


        if action == "device_connections":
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
                "backup_form": FormBackup(),
               "device_form": FormDeviceConnections()}
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reboot":
            form = FormReboot(request.POST)
            context["formreboot"] = form

            if form.is_valid():
                context["Found_devices"] = ""

        elif action in ("copy_to_device", "copy_here"):
            backup_form = FormBackup(request.POST)
            context["backup_form"] = backup_form
            if backup_form.is_valid():
                device = backup_form.cleaned_data["device"]
                transfer_type = backup_form.cleaned_data["transfer_type"]
                mode_label = dict(FormBackup.TRANSFER_CHOICES).get(transfer_type)
                direction = f"на устройство «{device}»" if action == "copy_to_device" else f"с устройства «{device}» сюда"
                context["backup_status"] = f"Запущено копирование ({mode_label}) {direction}."

        

    return render(request, "BackApp/BackApp/BackApp.html",context)