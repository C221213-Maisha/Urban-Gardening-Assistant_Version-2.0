from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .auth import (clear_failures, farmer_required, get_current_farmer, is_locked_out, login_farmer,
                   logout_farmer, record_failure, safe_next)
from .forms import FarmerDetailsForm, FarmerSignUpForm, PHONE_RE
from .models import Farmer

LOGIN_ERROR = "Invalid phone number or password."
LOCKED_ERROR = "Too many failed attempts. Please wait 15 minutes and try again."

# Checked when the phone number is unknown, so a wrong number takes as long as a wrong password
# and the reply time does not reveal which numbers have accounts.
_DUMMY_HASH = make_password("not-a-real-password")


def signup(request):
    if get_current_farmer(request):
        return redirect('dashboard_after_login')
    if request.method == 'POST':
        form = FarmerSignUpForm(request.POST)
        if form.is_valid():
            farmer = form.save(commit=False)
            farmer.password = make_password(form.cleaned_data['password'])
            farmer.save()
            login_farmer(request, farmer)
            messages.success(request, f"Welcome, {farmer.name}. Your account is ready.")
            return redirect('dashboard_after_login')
    else:
        form = FarmerSignUpForm()
    return render(request, 'signup.html', {'form': form})


def login_view(request):
    if get_current_farmer(request):
        return redirect(safe_next(request))
    context = {'next': request.POST.get('next') or request.GET.get('next', '')}
    if request.method == 'POST':
        phone = "".join((request.POST.get('phone') or "").split())[:20]
        password = request.POST.get('password') or ""
        context['phone'] = phone

        if is_locked_out(request, phone):
            context['error'] = LOCKED_ERROR
            return render(request, 'login.html', context, status=429)

        farmer = Farmer.objects.filter(phone=phone).first() if PHONE_RE.match(phone) else None
        if farmer is not None and check_password(password, farmer.password):
            clear_failures(request, phone)
            login_farmer(request, farmer)
            return redirect(safe_next(request))

        if farmer is None:
            check_password(password, _DUMMY_HASH)
        record_failure(request, phone)
        context['error'] = LOGIN_ERROR
        return render(request, 'login.html', context, status=401)

    return render(request, 'login.html', context)


@require_POST
def logout_view(request):
    logout_farmer(request)
    messages.success(request, "You have logged out.")
    return redirect('login')


@farmer_required
def edit_details(request):
    farmer = get_current_farmer(request)
    if request.method == 'POST':
        form = FarmerDetailsForm(request.POST, farmer=farmer)
        if form.is_valid():
            farmer.name = form.cleaned_data['name']
            farmer.phone = form.cleaned_data['phone']
            password_changed = bool(form.cleaned_data.get('new_password'))
            if password_changed:
                farmer.password = make_password(form.cleaned_data['new_password'])
            farmer.save()
            if password_changed:
                login_farmer(request, farmer)   # new session id after a password change
            messages.success(request, "Your details are saved.")
            return redirect('dashboard_after_login')
    else:
        form = FarmerDetailsForm(farmer=farmer, initial={'name': farmer.name, 'phone': farmer.phone})
    return render(request, 'edit_details.html', {'form': form})
