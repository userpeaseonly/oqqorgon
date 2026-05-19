from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext as _
from django.db.models import Count, Q

from .models import Branch, CustomUser
from .forms import BranchForm, TeacherCreationForm, PhoneAuthenticationForm


def login_view(request):
    """Phone-based login view"""
    # Redirect if already authenticated
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        form = PhoneAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            phone_number = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=phone_number, password=password)
            
            if user is not None:
                auth_login(request, user)
                messages.success(request, _('Welcome back, {}!').format(user.full_name or user.phone_number))

                # Teachers go to the teacher portal; everyone else to the CRM
                if user.is_teacher and not user.is_superuser:
                    return redirect('teacher:dashboard')

                next_page = request.GET.get('next', 'dashboard:home')
                return redirect(next_page)
            else:
                messages.error(request, _('Invalid phone number or password.'))
        else:
            messages.error(request, _('Please correct the errors below.'))
    else:
        form = PhoneAuthenticationForm()
    
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    """Logout view"""
    auth_logout(request)
    messages.success(request, _('You have been logged out successfully.'))
    return redirect('users:login')


@login_required
def branch_list(request):
    """List all branches with statistics"""
    branches = Branch.objects.annotate(
        groups_count=Count('groups', distinct=True),
        rooms_count=Count('rooms', distinct=True)
    ).order_by('-created_at')
    
    context = {
        'branches': branches,
        'total_branches': branches.count(),
    }
    
    # If HTMX request, return only the content part
    if request.headers.get('HX-Request'):
        return render(request, 'users/branches/partials/branch_list_content.html', context)
    
    return render(request, 'users/branches/branch_list.html', context)


@login_required
def branch_detail(request, pk):
    """Display branch details with related groups and rooms"""
    branch = get_object_or_404(Branch, pk=pk)
    groups = branch.groups.all()[:10]  # Latest 10 groups
    rooms = branch.rooms.all()
    
    context = {
        'branch': branch,
        'groups': groups,
        'rooms': rooms,
        'total_groups': branch.groups.count(),
        'total_rooms': rooms.count(),
    }
    return render(request, 'users/branches/branch_detail.html', context)


@login_required
def branch_create(request):
    """Create a new branch"""
    if request.method == 'POST':
        form = BranchForm(request.POST)
        if form.is_valid():
            branch = form.save()
            messages.success(request, _('Branch created successfully!'))
            return redirect('users:branch_detail', pk=branch.pk)
    else:
        form = BranchForm()
    
    context = {
        'form': form,
        'title': _('Create Branch')
    }
    return render(request, 'users/branches/branch_form.html', context)

@login_required
def branch_edit(request, pk):
    """Edit an existing branch"""
    branch = get_object_or_404(Branch, pk=pk)
    
    if request.method == 'POST':
        form = BranchForm(request.POST, instance=branch)
        if form.is_valid():
            form.save()
            messages.success(request, _('Branch updated successfully!'))
            return redirect('users:branch_detail', pk=branch.pk)
    else:
        form = BranchForm(instance=branch)
    
    context = {
        'form': form,
        'branch': branch,
        'title': _('Edit Branch')
    }
    return render(request, 'users/branches/branch_form.html', context)


@login_required
def branch_delete(request, pk):
    """Delete a branch"""
    branch = get_object_or_404(Branch, pk=pk)
    
    if request.method == 'POST':
        branch_name = branch.name
        branch.delete()
        messages.success(request, _(f'Branch "{branch_name}" deleted successfully!'))
        return redirect('users:branch_list')
    
    context = {
        'branch': branch,
        'groups_count': branch.groups.count(),
        'rooms_count': branch.rooms.count(),
    }
    return render(request, 'users/branches/branch_confirm_delete.html', context)


@login_required
def teacher_list(request):
    """List all teachers with their statistics"""
    teachers = CustomUser.objects.filter(is_teacher=True, is_active=True).select_related('employee').prefetch_related('teaching_groups')
    
    # Filtering
    branch_id = request.GET.get('branch')
    search = request.GET.get('search')
    has_employee = request.GET.get('has_employee')
    
    if branch_id:
        teachers = teachers.filter(
            Q(teaching_groups__branch_id=branch_id) | Q(employee__branch_id=branch_id)
        ).distinct()
    
    if search:
        teachers = teachers.filter(
            Q(full_name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone_number__icontains=search) |
            Q(employee__specialization__icontains=search)
        ).distinct()
    
    if has_employee == 'yes':
        teachers = teachers.filter(employee__isnull=False)
    elif has_employee == 'no':
        teachers = teachers.filter(employee__isnull=True)
    
    # Annotate with counts
    teachers = teachers.annotate(
        groups_count=Count('teaching_groups', distinct=True)
    )
    
    # Statistics
    total_teachers = CustomUser.objects.filter(is_teacher=True, is_active=True).count()
    with_employee = CustomUser.objects.filter(is_teacher=True, is_active=True, employee__isnull=False).count()
    active_teaching = CustomUser.objects.filter(is_teacher=True, is_active=True, teaching_groups__isnull=False).distinct().count()
    
    # Get branches for filter
    branches = Branch.objects.all()
    
    context = {
        'teachers': teachers,
        'stats': {
            'total_teachers': total_teachers,
            'with_employee': with_employee,
            'active_teaching': active_teaching,
            'available': total_teachers - active_teaching,
        },
        'branches': branches,
    }
    
    # If HTMX request, return only the content part
    if request.headers.get('HX-Request'):
        return render(request, 'users/teachers/partials/teacher_list_content.html', context)
    
    return render(request, 'users/teachers/teacher_list.html', context)


@login_required
def teacher_detail(request, pk):
    """Display teacher details with their groups and schedule"""
    teacher = get_object_or_404(CustomUser.objects.select_related('employee').prefetch_related('teaching_groups'), pk=pk, is_teacher=True)
    
    # Get groups with related data
    groups = teacher.teaching_groups.select_related('course', 'branch', 'room').order_by('-start_date')
    active_groups = groups.filter(status='active')
    
    # Get employee record if exists
    employee = None
    try:
        employee = teacher.employee
    except:
        pass
    
    # Calculate statistics
    total_groups = groups.count()
    active_groups_count = active_groups.count()
    
    # Get students count across all active groups
    total_students = sum(group.current_students_count for group in active_groups)
    
    context = {
        'teacher': teacher,
        'employee': employee,
        'groups': groups,
        'active_groups': active_groups,
        'stats': {
            'total_groups': total_groups,
            'active_groups': active_groups_count,
            'completed_groups': groups.filter(status='completed').count(),
            'total_students': total_students,
        }
    }
    return render(request, 'users/teachers/teacher_detail.html', context)


@login_required
def teacher_create(request):
    """Create a new teacher with user and employee records"""
    if request.method == 'POST':
        form = TeacherCreationForm(request.POST)
        if form.is_valid():
            teacher = form.save()
            messages.success(request, _('Teacher created successfully!'))
            return redirect('users:teacher_detail', pk=teacher.pk)
    else:
        form = TeacherCreationForm()
    
    return render(request, 'users/teachers/teacher_form.html', {
        'form': form,
        'title': _('Create Teacher')
    })

