from django.db import models
from django.db.models import Avg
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

    def get_avg_rate(self):
        avg = self.reviews.filter(is_moderated=True).aggregate(avg=Avg('rate'))['avg']
        return round(avg or 0, 1)


class Review(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews',
                               verbose_name='Автор')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name='Товар')
    review_text = models.TextField(verbose_name='Текст отзыва')
    rate = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name='Оценка')
    is_moderated = models.BooleanField(default=False, verbose_name='Промодерирован')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата редактирования')

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f'{self.author} — {self.product}'

