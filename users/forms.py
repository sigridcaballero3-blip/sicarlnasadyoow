from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import UserProfile, FoodRequest


class UserRegistrationForm(UserCreationForm):
    """Form for user registration with additional fields"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email'
        })
    )
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )

    class Meta:
        model = User
        fields = ('email', 'username', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter password'
        })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('This username is already taken.')
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create UserProfile with selected role
            UserProfile.objects.create(
                user=user,
                role=self.cleaned_data['role']
            )
        return user


class UserLoginForm(AuthenticationForm):
    """Form for user login"""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )
    role = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )


class FoodRequestForm(forms.ModelForm):
    """Form for creating and updating food requests"""
    
    NEED_CHOICES = [
        ('water', 'Water'),
        ('food', 'Food'),
        ('shelter', 'Shelter'),
        ('medical', 'Medical Supplies'),
        ('clothing', 'Clothing'),
        ('hygiene', 'Hygiene Kits'),
        ('other', 'Other')
    ]
    
    need_selector = forms.ChoiceField(
        choices=NEED_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'need-selector'
        })
    )
    
    class Meta:
        model = FoodRequest
        fields = ('title', 'type_of_disaster', 'description', 'phone_number', 'need_quantity')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Requester name'
            }),
            'type_of_disaster': forms.Select(attrs={
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Address',
                'rows': 4
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number'
            }),
            'need_quantity': forms.HiddenInput()
        }
    
    def clean(self):
        cleaned_data = super().clean()
        need_type_data = self.data.get('need_type_data', '')
        if not need_type_data:
            raise forms.ValidationError('Please add at least one survival need.')
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        need_type_data = self.data.get('need_type_data', '')
        instance.need_type = need_type_data
        if commit:
            instance.save()
        return instance
