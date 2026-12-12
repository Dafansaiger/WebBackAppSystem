import ctypes
import json
import os
import platform
import subprocess
import psutil


def get_drive_details(part) -> dict:
    """Дополняет объект раздела psutil названием, меткой тома и серийным номером."""
    system = platform.system()
    info = {
        "device": part.device,
        "mountpoint": part.mountpoint,
        "model": None,
        "label": None,
        "serial": None,
    }

    if system == "Windows":
        # 1. Быстро получаем метку тома (имя раздела в Проводнике) через WinAPI
        buf = ctypes.create_unicode_buffer(1024)
        ctypes.windll.kernel32.GetVolumeInformationW(
            ctypes.c_wchar_p(part.mountpoint), buf, ctypes.sizeof(buf),
            None, None, None, None, 0
        )
        info["label"] = buf.value or None

        # 2. За один вызов PowerShell берём модель и серийник физического диска
        letter = part.device.rstrip("\\:")
        ps_cmd = (
            f"$d = Get-Partition -DriveLetter '{letter}' -ErrorAction SilentlyContinue | Get-Disk; "
            "if ($d) { [PSCustomObject]@{ model=$d.FriendlyName; serial=$d.SerialNumber } | ConvertTo-Json }"
        )
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True, text=True, encoding="cp866"
        )
        if res.stdout.strip():
            data = json.loads(res.stdout)
            info["model"] = (data.get("model") or "").strip() or None
            info["serial"] = (data.get("serial") or "").strip() or None

    elif system == "Linux":
        # lsblk отдаёт MODEL, LABEL и SERIAL для конкретного раздела
        res = subprocess.run(
            ["lsblk", "-J", "-o", "MODEL,LABEL,SERIAL", part.device],
            capture_output=True, text=True
        )
        if res.stdout.strip():
            devs = json.loads(res.stdout).get("blockdevices", [])
            if devs:
                info["model"] = (devs[0].get("model") or "").strip() or None
                info["label"] = devs[0].get("label")
                info["serial"] = (devs[0].get("serial") or "").strip() or None

    elif system == "Darwin":  # macOS
        info["label"] = os.path.basename(part.mountpoint)
        res = subprocess.run(
            ["diskutil", "info", part.device],
            capture_output=True, text=True
        )
        for line in res.stdout.splitlines():
            if "Device / Media Name:" in line:
                info["model"] = line.split(":", 1)[1].strip()
            elif "Volume UUID:" in line:
                info["serial"] = line.split(":", 1)[1].strip()

    return info

def GetDevicesUSB():
    return [get_drive_details(part) for part in psutil.disk_partitions(all=False)]
