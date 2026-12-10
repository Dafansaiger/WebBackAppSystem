from django import forms


class FormFind(forms.Form):
    name = forms.CharField(
        max_length=100,
        label="Ваше имя",
        widget=forms.TextInput(attrs={
            "placeholder": "Введите имя",
            "class": "form-control"
        }))
    
class FormReboot(forms.Form):
    name = forms.BooleanField(
        required=False,
        widget=forms.HiddenInput()
        )


def device_choices():
    # Автоматически подхватит модель Device из models.py, если она есть;
    # пока её нет — используется заглушка.
    try:
        from .models import BackAppDevice
        names = list(BackAppDevice.objects.values_list("Name", flat=True))
    except Exception:
        names = ["Компьютер-1", "Компьютер-2", "Коммутатор-1", "Сервер-1"]
    return [("", "— выберите устройство —")] + [(n, n) for n in names]


class FormDeviceConnections(forms.Form):
    device = forms.ChoiceField(
        label="Устройство",
        choices=device_choices,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}))


class FormFolderSettings(forms.Form):
    main_folder = forms.CharField(
        max_length=255,
        label="Основная папка для копирования",
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "Выберите папку через проводник или введите путь",
            "class": "form-control",
            "id": "id_main_folder"
        }))
    archive_folder = forms.CharField(
        max_length=255,
        label="Папка для копирования архива",
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "Выберите папку через проводник или введите путь",
            "class": "form-control",
            "id": "id_archive_folder"
        }))


class FormBackup(FormDeviceConnections):
    TRANSFER_CHOICES = [
        ("main", "Основную папку"),
        ("archive", "Архив"),
        ("both", "Оба"),
    ]
    transfer_type = forms.ChoiceField(
        label="Что перекидывать",
        choices=TRANSFER_CHOICES,
        initial="both",
        widget=forms.RadioSelect(attrs={"class": "form-check-input"}))
