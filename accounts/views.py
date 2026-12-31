from datetime import timedelta

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from .forms import RegisterForm
from .models import EmailVerification

VERIFICATION_HOURS = 24


def _send_verification_email(request, user, verification):
    """Отправляет письмо с ссылкой подтверждения (ссылку всегда можно показать на странице)."""
    verify_url = (
        request.build_absolute_uri(reverse('verify', args=[verification.token]))
        if request is not None
        else reverse('verify', args=[verification.token])
    )
    subject = f"Подтвердите почту — магазин брошек «{settings.DEFAULT_FROM_EMAIL.split('@')[0].capitalize()}»"
    message = (
        f"Здравствуйте, {user.username}!\n\n"
        f"Мы рады видеть вас в нашем магазине брошек.\n"
        f"Пожалуйста, подтвердите адрес {user.email} по ссылке:\n\n"
        f"{verify_url}\n\n"
        f"Ссылка действует {VERIFICATION_HOURS} часов.\n"
        f"Если вы не регистрировались — просто проигнорируйте это письмо.\n\n"
        f"С любовью, команда магазина брошек"
    )
    try:
        email = EmailMessage(
            subject=subject,
            body=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
        )
        email.send(fail_silently=False)
    except Exception:
        # Письмо может не улететь (нет SMTP-конфига) — не роняем регистрацию,
        # пользователь получит прямую ссылку на странице register_sent.
        pass


def register(request):
    if request.user.is_authenticated:
        return redirect('product_list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.email = form.cleaned_data['email']
            user.save()
            verification = EmailVerification.objects.create(
                user=user,
                email=user.email,
                expires_at=timezone.now() + timedelta(hours=VERIFICATION_HOURS),
            )
            _send_verification_email(request, user, verification)
            return render(request, 'accounts/register_sent.html', {
                'user': user,
                'token': verification.token,
                'verify_url': request.build_absolute_uri(reverse('verify', args=[verification.token])),
            })
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def verify(request, token):
    try:
        verification = EmailVerification.objects.get(token=token)
    except EmailVerification.DoesNotExist:
        return render(request, 'accounts/verify.html', {
            'error': 'Ссылка подтверждения неверна или уже использована.',
        })
    if verification.is_confirmed:
        user = verification.user
        login(request, user)
        return redirect('product_list')
    if timezone.now() > verification.expires_at:
        return render(request, 'accounts/verify.html', {
            'error': 'Срок действия ссылки истёк. Пожалуйста, запросите новую.',
            'resend': True,
        })
    user = verification.user
    user.is_active = True
    user.save()
    verification.is_confirmed = True
    verification.save()
    login(request, user)
    return redirect('product_list')


def resend(request):
    """Повторная отправка ссылки подтверждения по адресу почты.

    Доступно без входа: неподтверждённый пользователь не может войти,
    поэтому resend — единственный способ вернуть себе ссылку.
    """
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip().lower()
        user = User.objects.filter(email__iexact=email).first()
        if user is not None:
            verification, _ = EmailVerification.objects.update_or_create(
                user=user,
                defaults={
                    'email': user.email,
                    'expires_at': timezone.now() + timedelta(hours=VERIFICATION_HOURS),
                },
            )
            _send_verification_email(request, user, verification)
            return render(request, 'accounts/register_sent.html', {
                'user': user,
                'token': verification.token,
                'verify_url': request.build_absolute_uri(reverse('verify', args=[verification.token])),
            })
        context = {'error': 'Пользователь с такой почтой не найден. Проверьте адрес или зарегистрируйтесь заново.'}
    else:
        context = {}
    return render(request, 'accounts/resend.html', context)
