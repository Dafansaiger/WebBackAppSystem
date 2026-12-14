import platform
import socket
import subprocess

def get_system_info() -> dict:
    hostname = socket.gethostname()
    serial_number = None
    system = platform.system()

    try:
        if system == "Windows":
            cmd = ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_BaseBoard).SerialNumber"]
            output = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
            serial_number = output.strip()
        elif system == "Linux":
            # Чтение из sysfs (обычно не требует прав root на новых ядрах, но может быть недоступно)
            try:
                with open("/sys/class/dmi/id/board_serial", "r", encoding="utf-8") as f:
                    serial_number = f.read().strip()
            except PermissionError:
                cmd = ["sudo", "dmidecode", "-s", "baseboard-serial-number"]
                output = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL)
                serial_number = output.strip()
    except Exception:
        serial_number = "Unknown"

    return {
        "hostname": hostname,
        "motherboard_serial": serial_number or "Unknown"
    }
