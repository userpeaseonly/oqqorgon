from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils.translation import gettext as _
from .models import Branch
from .forms import BranchForm, PhoneAuthenticationForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('/')

    if request.method == 'POST':
        form = PhoneAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/')
    else:
        form = PhoneAuthenticationForm()
        
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('users:login')

@login_required
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def branch_list(request):
    branches = Branch.objects.all()
    return render(request, 'users/branch_list.html', {'branches': branches})

@login_required
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def branch_create(request):
    if request.method == 'POST':
        form = BranchForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _("Branch created successfully."))
            return redirect('users:branch_list')
    else:
        form = BranchForm()
        
    return render(request, 'users/branch_form.html', {'form': form, 'action': _('Create')})

@login_required
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def branch_edit(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == 'POST':
        form = BranchForm(request.POST, instance=branch)
        if form.is_valid():
            form.save()
            messages.success(request, _("Branch updated successfully."))
            return redirect('users:branch_list')
    else:
        form = BranchForm(instance=branch)
        
    return render(request, 'users/branch_form.html', {'form': form, 'action': _('Edit')})

@login_required
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def branch_delete(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == 'POST':
        branch.delete()
        messages.success(request, _("Branch deleted successfully."))
        return redirect('users:branch_list')
    return render(request, 'users/branch_confirm_delete.html', {'branch': branch})

@login_required
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def branch_detail(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    return render(request, 'users/branch_detail.html', {'branch': branch})
