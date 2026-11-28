from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse


class Product(models.Model):
    HOME = 'Home'
    GADGETS = 'Gadgets'
    GUNS = 'Guns'

    CATEGORY_CHOICES = [
        (HOME, 'Home'),
        (GADGETS, 'Gadgets'),
        (GUNS, 'Guns'),
    ]

    name = models.CharField('Товар', max_length=50)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, verbose_name='Категория')
    description = models.TextField('Описание', null=True, blank=True)
    image = models.ImageField('Картинка', upload_to='product/%Y/%m', null=True, blank=True)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('product:detail', kwargs={'pk': self.pk})


class Review(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews',
                               verbose_name='Автор')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    review_text = models.TextField(verbose_name='Текст отзыва')
    rate = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    is_moderated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

