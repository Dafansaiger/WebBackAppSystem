from django.db import models

# Create your models here.

class BackAppDevice(models.Model):
    Name = models.CharField(max_length=100)
    SerialNumber = models.CharField(max_length=100,default="")


class BackAppTransaction(models.Model):
    FromDevice=models.ForeignKey('BackAppDevice',on_delete=models.CASCADE,related_name="FromDevice")
    ToDevice=models.ForeignKey('BackAppDevice',on_delete=models.CASCADE,related_name="ToDevice")
    Date = models.DateField(auto_now=True)

class BackAppFoundDevices(models.Model):
    Device = models.ForeignKey('BackAppDevice',on_delete=models.CASCADE,related_name="Device")
    Date = models.DateField(auto_now=True)

class BackAppSelectedForders(models.Model):
    MainFolder = models.CharField(max_length=500)
    ArchiveFolder = models.CharField(max_length=500)
    Date = models.DateField(auto_now=True)