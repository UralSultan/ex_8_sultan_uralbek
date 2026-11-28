from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import ProductForm, ReviewForm
from .models import Product, Review


class ProductListView(ListView):
    model = Product
    template_name = 'product/product_list.html'
    context_object_name = 'products'
    ordering = ('-pk',)


class ProductDetailView(DetailView):
    model = Product
    template_name = 'product/product_detail.html'
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        reviews = self.object.reviews.select_related('author')
        if not self.request.user.has_perm('product.change_review'):
            reviews = reviews.filter(is_moderated=True)
        context['reviews'] = reviews
        return context


class ProductCreateView(PermissionRequiredMixin, CreateView):
    permission_required = 'product.add_product'
    model = Product
    form_class = ProductForm
    template_name = 'product/product_form.html'


class ProductUpdateView(PermissionRequiredMixin, UpdateView):
    permission_required = 'product.change_product'
    model = Product
    form_class = ProductForm
    template_name = 'product/product_form.html'
    context_object_name = 'product'


class ProductDeleteView(PermissionRequiredMixin, DeleteView):
    permission_required = 'product.delete_product'
    model = Product
    template_name = 'product/product_confirm_delete.html'
    context_object_name = 'product'
    success_url = reverse_lazy('product:list')


class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = 'product/review_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.product = get_object_or_404(Product, pk=kwargs['pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        del form.fields['is_moderated']
        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = self.product
        return context

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.product = self.product
        form.instance.is_moderated = False
        messages.success(self.request, 'Отзыв отправлен на модерацию и появится после проверки.')
        return super().form_valid(form)

    def get_success_url(self):
        return self.product.get_absolute_url()


class ReviewUpdateView(UserPassesTestMixin, UpdateView):
    model = Review
    form_class = ReviewForm
    template_name = 'product/review_form.html'
    context_object_name = 'review'

    def test_func(self):
        return self.get_object().author == self.request.user or self.request.user.has_perm('product.change_review')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not self.request.user.has_perm('product.change_review'):
            del form.fields['is_moderated']
        return form

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['product'] = self.object.product
        return context

    def form_valid(self, form):
        if not self.request.user.has_perm('product.change_review'):
            form.instance.is_moderated = False
            messages.success(self.request, 'Отзыв изменён и отправлен на повторную модерацию.')
        return super().form_valid(form)

    def get_success_url(self):
        return self.object.product.get_absolute_url()


class ReviewDeleteView(UserPassesTestMixin, DeleteView):
    model = Review
    template_name = 'product/review_confirm_delete.html'
    context_object_name = 'review'

    def test_func(self):
        return self.get_object().author == self.request.user or self.request.user.has_perm('product.delete_review')

    def get_success_url(self):
        return self.object.product.get_absolute_url()


class UnmoderatedReviewListView(PermissionRequiredMixin, ListView):
    permission_required = 'product.change_review'
    template_name = 'product/review_unmoderated.html'
    context_object_name = 'reviews'

    def get_queryset(self):
        return Review.objects.filter(is_moderated=False).select_related('author', 'product').order_by('-updated_at')
