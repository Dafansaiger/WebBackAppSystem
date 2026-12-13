from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name='Home'),
    path('Graph/',views.Graph,name='Graph'),
    path('BackApp/',views.BackApp,name='BackApp'),
    path("browse_folder/",views.browse_folder,name="browse_folder")
]