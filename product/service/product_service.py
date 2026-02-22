from ..model.models import Product

class ProductService:
    
    # Este método se puede usar para crear un nuevo producto, recibiendo los datos necesarios como argumentos.
    @staticmethod
    def create_product(**data) -> Product:
        return Product.objects.create(**data)
    
    # Este método se puede usar para listar todos los productos,
    # con la opción de filtrar solo productos activos.
    @staticmethod
    def list_products(active_only: bool = True):
        if active_only:
            return Product.active.all().order_by("-id")
        return Product.objects.all().order_by("-id")
    
    
    # Este método se puede usar para obtener un producto específico por su ID,
    # con la opción de filtrar solo productos activos.
    @staticmethod
    def get_product_by_id(product_id: int, active_only: bool = False):
        try:
            if active_only:
                return Product.active.get(id=product_id)
            return Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return None


    # Este método se puede usar para actualizar un producto existente,
    # recibiendo el producto a actualizar y los nuevos datos como argumentos.
    @staticmethod
    def update_product(product: Product, **data) -> Product:
        for field, value in data.items():
            setattr(product, field, value)
        product.save()
        return product


    # Este método se puede usar para realizar una eliminación lógica, marcando el producto como inactivo.
    @staticmethod
    def delete_product(product: Product) -> Product:
        """Borrado lógico: mantiene el registro pero lo desactiva"""
        product.is_active = False
        product.save()
        return product

    # Este método se puede usar para recuperar un producto que ha sido marcado como inactivo.
    @staticmethod
    def restore_product(product: Product) -> Product:
        """Recuperación: vuelve a activar el producto"""
        product.is_active = True
        product.save()
        return product
    
    