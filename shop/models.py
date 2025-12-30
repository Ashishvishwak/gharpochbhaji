from django.db import models
from django.utils.text import slugify
import datetime
import os

# Create your models here.

def file_upload(request, filename):
    old_file = filename
    time_now = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    filename = f"{time_now}{old_file}"
    return os.path.join('products/', filename)

# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=200)
    category_slug = models.SlugField(max_length=200,unique=True,default=None)
    img = models.ImageField(upload_to='banners/', blank=True, null=True)
    
    class Meta:
        verbose_name = 'category'
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(null=True, blank=True, default=None)

    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    
    price = models.IntegerField()
    weight = models.IntegerField(default=1000)
    display_weight = models.IntegerField(default=1000,null=True, blank=True)
    primary_image = models.ImageField(upload_to=file_upload)

    is_quantity = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    created_date = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)

    description = models.TextField(max_length=500,null=True, blank=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.slug = slugify(self.name)
        super(Product, self).save(*args, **kwargs)