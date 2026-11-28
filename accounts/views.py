from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth.views import PasswordChangeView
from django.urls import reverse
from django.views.generic import CreateView, DetailView, UpdateView
from product.views import is_moderator
from .forms import RegisterForm, UserUpdateForm


class RegisterView(CreateView):
    model = User
    form_class = RegisterForm
    template_name = 'accounts/form.html'
    extra_context = {'title': 'Регистрация', 'button': 'Зарегистрироваться'}

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

    def get_success_url(self):
        return reverse('accounts:detail', kwargs={'pk': self.object.pk})


class UserDetailView(DetailView):
    model = User
    template_name = 'accounts/user_detail.html'
    context_object_name = 'profile_user'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        reviews = self.object.reviews.select_related('product', 'author')
        if self.request.user != self.object and not is_moderator(self.request.user):
            reviews = reviews.filter(is_moderated=True)
        context['reviews'] = reviews
        return context


class UserUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = 'accounts/form.html'
    extra_context = {'title': 'Личный кабинет', 'button': 'Сохранить'}

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Данные сохранены.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('accounts:detail', kwargs={'pk': self.request.user.pk})


class UserPasswordChangeView(PasswordChangeView):
    template_name = 'accounts/form.html'
    extra_context = {'title': 'Смена пароля', 'button': 'Сменить пароль'}

    def form_valid(self, form):
        messages.success(self.request, 'Пароль изменён.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('accounts:detail', kwargs={'pk': self.request.user.pk})
