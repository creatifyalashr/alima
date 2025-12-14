from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse, HttpResponseForbidden
from django.contrib.auth.models import *
from django.contrib.auth import authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages, auth
import qrcode
from django.core.files.base import ContentFile
from io import BytesIO
from .models import *

def index(request):
    if request.user.is_authenticated:
        user_object = User.objects.get(username=request.user.username)
        user_profile = Profile.objects.get(user=user_object)
        ticket_list = Ticket.objects.all()
        pending_tickets = Ticket.objects.filter(status="pending", santri=user_profile)
        not_pending_tickets = Ticket.objects.filter(status__in=["approved", "done"], santri=user_profile)
        
        if user_profile.role.role == 'admin':
            
            return render(request, 'admin-dashboard.html', {
                "ticket_list": ticket_list
            })
        else:
            return render(request, 'santri-dashboard.html', {
                "pending": pending_tickets,
                "not_pending": not_pending_tickets,
                "profile": user_profile
            })
    else:
        return render(request, 'login-page.html')


def signin(request):
    if request.method == "POST":
        id = request.POST['id']
        password = request.POST['password']

        user = authenticate(username=id, password=password)

        if user != None:
            auth.login(request, user)
            return redirect('index')
        else: 
            messages.info(request, "Credential invalid")
            return redirect('index')
        
@login_required(login_url='index')
def signout(request):
    auth.logout(request)
    return redirect('index')

def form_izin(request):
    all_jenis = JenisIzin.objects.all()
    return render(request, "form-permintaan-izin.html", {
        "all_jenis": all_jenis
    })

def checkin(request, token):
    ticket = get_object_or_404(Ticket, token=token)

    return render(request, "approve_checkin.html", {
        "ticket": ticket
    })

def checkin_approve(request):
    token = request.POST['token']
    password = request.POST['password']
    answer = "yelansa"
    ticket = get_object_or_404(Ticket, token=token)

    if ticket.status == 'done':
        return HttpResponse("Ticket already checked in.")

    if password == answer:
        ticket.status = 'done'
        ticket.save()
        return HttpResponse("Check-in successful! Student is now marked as returned.")
    else:
        return render(request, "approve_checkin.html", {
            "ticket": ticket
        })

    

def create_ticket(request):
    profile = Profile.objects.get(user=request.user)
    jenis_list = JenisIzin.objects.all()
    pending_tickets = Ticket.objects.filter(status="pending", santri=profile)
    not_pending_tickets = Ticket.objects.filter(status__in=["approved", "done"], santri=profile)
    if request.method == "POST":
        date_start = request.POST.get("date-start")
        date_end = request.POST.get("date-end")
        jenis_id = request.POST.get("jenis_izin")

        jenis = JenisIzin.objects.get(id=jenis_id)
        Ticket.objects.create(
            santri=profile,
            date_start=date_start,
            date_end=date_end,
            jenis_izin=jenis,
            status="pending"
        )

        
    return render(request, 'santri-dashboard.html', {
        "pending": pending_tickets,
        "not_pending": not_pending_tickets,
        "profile": profile
    })

@login_required(login_url='index')
def view_ticket(request, token):
    requested_ticket = Ticket.objects.get(token=token)
    return render(request, "view_ticket.html", {
        "ticket": requested_ticket
    })

def generate_qr_code(ticket, request):
    url =  request.build_absolute_uri(f"/checkin/{ticket.token}/") #f"http://127.0.0.1:8000/checkin/{ticket.token}/"
    qr = qrcode.make(url)
    buffer = BytesIO()
    qr.save(buffer, format='PNG')

    ticket.qr_image.save(f"ticket_{ticket.id}.png", ContentFile(buffer.getvalue()), save=False)

@login_required(login_url='index')
def approve_ticket(request, token):
    profile = Profile.objects.get(user=request.user)
    ticket_list = Ticket.objects.all()
    if profile.role.role != "admin":
        return HttpResponseForbidden("You are not allowed")
    ticket = Ticket.objects.get(token=token)

    ticket.status = "approved"
    generate_qr_code(ticket, request)
    ticket.save()

    return render(request, "admin-dashboard.html", {
        "ticket_list": ticket_list
    })