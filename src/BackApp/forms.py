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
