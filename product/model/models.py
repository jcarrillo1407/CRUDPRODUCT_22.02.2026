from django.db import models

# Este método se puede usar para realizar una eliminación lógica, marcando el producto como inactivo.
class ActiveProductManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_active=True)

# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    objects = models.Manager()      # El manager por defecto, para acceder a todos los productos.
    active = ActiveProductManager() # Manager personalizado para acceder solo a productos activos.

    def __str__(self):
        return self.name

    def is_in_stock(self):
        return self.stock > 0
    

