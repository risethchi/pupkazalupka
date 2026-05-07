from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from .models import User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'email', 'phone', 'password1', 'password2']


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label='Email')


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['name', 'surname', 'avatar', 'about', 'phone', 'github_url']

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        # Normalize phone number
        if phone.startswith('8'):
            phone = '+7' + phone[1:]
        if not phone.startswith('+7') and not phone.startswith('8'):
            raise forms.ValidationError('Неверный формат номера телефона')
        if User.objects.filter(phone=phone).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Этот номер телефона уже используется')
        return phone


class ChangePasswordForm(PasswordChangeForm):
    pass