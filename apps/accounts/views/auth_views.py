# --- Django ---
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

# --- Local ---
from accounts.forms.login_form import LoginForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('schedule:calendar')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, **form.cleaned_data)
        if user:
            login(request, user)
            return redirect(request.GET.get('next', 'schedule:calendar'))
        form.add_error(None, 'Identifiants incorrects.')
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('accounts:login')
