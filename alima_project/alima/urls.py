from importlib.resources import path
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('signin', views.signin, name="signin"),
    path('signout', views.signout, name="signout"),
    path('izin', views.form_izin, name="izin"),
    path('checkin/<uuid:token>/', views.checkin, name='checkin'),
    path("ticket/new/", views.create_ticket, name="create_ticket"),
    path('view_ticket/<uuid:token>', views.view_ticket, name="view_ticket"),
    path('approve_ticket/<uuid:token>', views.approve_ticket, name="approve_ticket"),
    path('checkin_approve', views.checkin_approve, name="checkin_approve")
]