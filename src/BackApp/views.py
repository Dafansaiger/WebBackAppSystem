from django.shortcuts import render
from .forms import FormDeviceConnections, FormReboot, FormFolderSettings, FormBackup
from .models import BackAppTransaction, BackAppDevice, BackAppSelectedForders
from django.db.models import Q
import os
import tkinter as tk
from tkinter import filedialog
from django.http import JsonResponse
from .GetUSB import GetDevicesUSB
from .GetComputer import get_system_info
from .CopyToFrom import CopyFROMMY, CopyTOMY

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
                context["connected_devices"] = BackAppTransaction.objects.filter(Q(FromDevice__Name=device)|Q(ToDevice__Name=device)).values_list('FromDevice__Name','ToDevice__Name','Date')

        elif action == "all_connections":
            seen = set()
            pairs = []
            for device, links in DEVICES_CONNECTIONS.items():
                for other in links:
                    pair = tuple(sorted((device, other)))
                    if pair not in seen:
                        seen.add(pair)
                        pairs.append((device, other))
            context["all_connections"] = BackAppTransaction.objects.all().values_list('FromDevice__Name','ToDevice__Name','Date')

    return render(request, "BackApp/BackApp/Graph.html", context)

def BackApp(request):

    found_devices = request.session.get("found_devices", [])

    context = {
        "formreboot": FormReboot(),
        "backup_form": FormBackup(session_devices=found_devices),
        "Found_devices": found_devices,
    }
    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reboot":
            form = FormReboot(request.POST)
            context["formreboot"] = form

            if form.is_valid():
                pairs = [
                    {
                        "Name": d["label"] or d["model"] or d["device"],
                        "Path": d["mountpoint"],
                        "SerialNumber": d["serial"],
                        "Status": "Static",
                    }
                    for d in GetDevicesUSB()
                ]
                request.session["found_devices"] = pairs
                context["Found_devices"] = pairs
                context["backup_form"] = FormBackup(session_devices=pairs)

        elif action in ("copy_to_device", "copy_here"):
            backup_form = FormBackup(request.POST, session_devices=found_devices)
            context["backup_form"] = backup_form
            if backup_form.is_valid():
                serial_number = backup_form.cleaned_data["device"]
                transfer_type = backup_form.cleaned_data["transfer_type"]
                selected_dev = next(
                    (dev for dev in found_devices if dev.get("SerialNumber") == serial_number),
                    None
                )
                device_name = selected_dev["Name"] if selected_dev else serial_number
                device_path = selected_dev["Path"] if selected_dev else ""

                mode_label = dict(FormBackup.TRANSFER_CHOICES).get(transfer_type)
                direction = f"на устройство «{device_name}»" if action == "copy_to_device" else f"с устройства «{device_name}» сюда"
                context["backup_status"] = f"Запущено копирование ({mode_label}) {direction}."

                print(serial_number, ' ', device_name)
                device = None
                if serial_number and selected_dev:
                    device, _ = BackAppDevice.objects.update_or_create(
                        SerialNumber=serial_number,
                        defaults={
                            "Name": device_name,
                            "Path": device_path,
                        }
                    )
                thisdevice = get_system_info()
                devicethis, _ = BackAppDevice.objects.update_or_create(
                    SerialNumber=thisdevice["motherboard_serial"],
                    defaults={
                        "Name": thisdevice["hostname"],
                        "Path": "Main"
                    }
                )

                folders = BackAppSelectedForders.objects.order_by("-Date", "-id").first()
                if folders and device_path and device:
                    tasks = []
                    if transfer_type in ("main", "both") and folders.MainFolder:
                        tasks.append((
                            folders.MainFolder,
                            os.path.join(device_path, os.path.basename(os.path.normpath(folders.MainFolder)))
                        ))
                    if transfer_type in ("archive", "both") and folders.ArchiveFolder:
                        tasks.append((
                            folders.ArchiveFolder,
                            os.path.join(device_path, os.path.basename(os.path.normpath(folders.ArchiveFolder)))
                        ))

                    for local_path, remote_path in tasks:
                        if action == "copy_to_device":
                            code = CopyFROMMY(local_path, remote_path)
                            from_dev, to_dev = devicethis, device
                        else:
                            code = CopyTOMY(local_path, remote_path)
                            from_dev, to_dev = device, devicethis
                        print("DEBUG:", "folders=", folders, "device=", device, "tasks=", tasks)
                        if code is not None and code < 8:
                            BackAppTransaction.objects.create(
                                FromDevice=from_dev,
                                ToDevice=to_dev,
                            )


    return render(request, "BackApp/BackApp/BackApp.html", context)

