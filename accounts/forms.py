from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Электронная почта')

    class Meta:
        model = User
        fields = ('username',)
        labels = {'username': 'Логин'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Пароль (повтор)'
        for field in self.fields.values():
            field.widget.attrs.setdefault('style', 'width:100%; padding:8px 10px; margin-bottom:10px; border:1px solid #d9cfc0; border-radius:8px;')
