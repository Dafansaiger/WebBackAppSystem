from django.db import models

# Create your models here.

class Status(models.Model):
    Name = models.CharField(max_length=100)

    @classmethod
    def GetStaticStatus(cls):
        return(cls.objects.get_or_create(Name='Static')[0])

    @classmethod
    def GetDynamicStatus(cls):
        return(cls.objects.get_or_create(Name='Dynamic')[0])

    @classmethod
    def GetNoneStatus(cls):
        return(cls.objects.get_or_create(Name='None')[0])

class BackAppDevice(models.Model):
    Name = models.CharField(max_length=100)
    SerialNumber = models.CharField(max_length=100,default="")
    Status = models.ForeignKey('Status',on_delete=models.CASCADE,related_name="Status")

class BackAppSelectedForders(models.Model):
    MainFolder = models.CharField(max_length=500)
    ArchiveFolder = models.CharField(max_length=500)
    Date = models.DateField(auto_now=True)

class BackAppDeviceView(models.Model):
    BaseDevice = models.ForeignKey('BackAppDevice',on_delete=models.CASCADE,related_name="BaseDevice")
    ViewedDevice=models.ForeignKey('BackAppDevice',on_delete=models.CASCADE,related_name="ViewedDevice")
    Path = models.CharField(max_length=100)
    RelPath = models.CharField(max_length=500)


class BackAppTransaction(models.Model):
    FromDevice=models.ForeignKey('BackAppDeviceView',on_delete=models.CASCADE,related_name="FromDevice")
    ToDevice=models.ForeignKey('BackAppDeviceView',on_delete=models.CASCADE,related_name="ToDevice")
    Date = models.DateField(auto_now=True)
