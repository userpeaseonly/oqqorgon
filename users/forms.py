from django.contrib.auth.forms import UserCreationForm, UserChangeForm, AuthenticationForm
from django import forms

from .models import CustomUser, Branch


class PhoneAuthenticationForm(AuthenticationForm):
    """Custom authentication form using phone number instead of username"""
    username = forms.CharField(
        label="Phone Number",
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': '+998901234567',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Enter your password'
        })
    )


class CustomUserCreationForm(UserCreationForm):

    class Meta:
        model = CustomUser
        fields = ("phone_number", "full_name")


class CustomUserChangeForm(UserChangeForm):

    class Meta:
        model = CustomUser
        fields = ("phone_number", "full_name")


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ['name', 'address']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter branch name'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Enter branch address',
                'rows': 4
            }),
        }


class TeacherCreationForm(forms.ModelForm):
    """Form for creating a new teacher with user and employee records"""
    
    # User fields
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': '+998901234567'
        })
    )
    full_name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter full name'
        })
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'email@example.com'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': 'Enter password'
        })
    )
    
    # Employee fields
    from employees.models import Employee
    
    branch = forms.ModelChoiceField(
        queryset=Branch.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    specialization = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'e.g., Mathematics, English, Physics'
        })
    )
    hire_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-input',
            'type': 'date'
        })
    )
    salary = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-input',
            'placeholder': '0.00',
            'step': '0.01'
        })
    )
    currency = forms.CharField(
        max_length=3,
        initial='UZS',
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'UZS'
        })
    )
    employment_type = forms.ChoiceField(
        choices=Employee.EMPLOYMENT_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    education = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'rows': 3,
            'placeholder': 'Degrees, certifications, etc.'
        })
    )
    experience = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'rows': 3,
            'placeholder': 'Previous teaching experience'
        })
    )
    
    class Meta:
        model = CustomUser
        fields = ['phone_number', 'full_name', 'email']
    
    def save(self, commit=True):
        from employees.models import Employee
        
        # Create user
        user = CustomUser(
            phone_number=self.cleaned_data['phone_number'],
            full_name=self.cleaned_data['full_name'],
            email=self.cleaned_data.get('email', ''),
            is_teacher=True  # Mark as teacher
        )
        user.set_password(self.cleaned_data['password'])
        
        if commit:
            user.save()
            
            # Create employee record
            Employee.objects.create(
                user=user,
                role='teacher',
                branch=self.cleaned_data['branch'],
                specialization=self.cleaned_data.get('specialization', ''),
                hire_date=self.cleaned_data['hire_date'],
                salary=self.cleaned_data['salary'],
                currency=self.cleaned_data['currency'],
                employment_type=self.cleaned_data['employment_type'],
                education=self.cleaned_data.get('education', ''),
                experience=self.cleaned_data.get('experience', ''),
                is_active=True
            )
        
        return user
