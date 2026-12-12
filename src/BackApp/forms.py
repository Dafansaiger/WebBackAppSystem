from django import forms

from django.forms import formset_factory

# 1. Описываем одну строку таблицы
class DeviceRowForm(forms.Form):
    name = forms.CharField(
        label="Имя",
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'readonly': True})
    )
    path = forms.CharField(
        label="Путь",
        max_length=500,
        widget=forms.TextInput(attrs={'class': 'form-control', 'readonly': True})
    )
    status = forms.ChoiceField(
        label="Статус",
        choices=[('Static', 'Static'), ('Dynamic', 'Dynamic')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

# 2. Создаём сложный тип — набор строк таблицы
DeviceTableFormSet = formset_factory(DeviceRowForm, extra=0)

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

    def __init__(self, *args, session_devices=None, **kwargs):
        super().__init__(*args, **kwargs)
        if session_devices is not None:
            base_choices = []
            
            for dev in session_devices:
                serial = str(dev.get("SerialNumber", ""))
                name = dev.get("Name", "")
                if serial:
                    # В value кладём серийный номер, в текст — Имя + Путь
                    base_choices.append((serial, f'{name} ({dev["Path"]})'))
            
            self.fields["device"].choices = base_choices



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
