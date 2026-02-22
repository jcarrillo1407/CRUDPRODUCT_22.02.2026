from urllib import request
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..model.serializers import ProductSerializer
from product.service.product_service import ProductService


class ProductListCreateView(APIView):
    
    # Este método se puede usar para listar todos los productos,
    # con la opción de incluir productos inactivos mediante un parámetro de consulta.
    def get(self, request):
        show_inactive = request.query_params.get("show_inactive", "false").lower() == "true"

        products = ProductService.list_products(active_only=not show_inactive)
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)


    # Este método se puede usar para crear un nuevo producto,
    # recibiendo los datos necesarios en el cuerpo de la solicitud. 
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = ProductService.create_product(**serializer.validated_data)
        return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)


# Esta vista se puede usar para manejar las operaciones de actualización (PUT)
# y actualización parcial (PATCH) de un producto específico.
class ProductDetailView(APIView):

    def put(self, request, pk):
        product = ProductService.get_product_by_id(pk, active_only=True)
        if not product:
            return Response({"error": "Producto no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductSerializer(product, data=request.data)
        serializer.is_valid(raise_exception=True)

        updated_product = ProductService.update_product(product, **serializer.validated_data)
        return Response(ProductSerializer(updated_product).data)

    def patch(self, request, pk):
        product = ProductService.get_product_by_id(pk, active_only=True)
        if not product:
            return Response({"error": "Producto no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductSerializer(product, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        updated_product = ProductService.update_product(product, **serializer.validated_data)
        return Response(ProductSerializer(updated_product).data)
    

    

    # Este método se puede usar para manejar la eliminación de un producto específico.
    def delete(self, request, pk):
        product = ProductService.get_product_by_id(pk)
        
        # Validación para evitar Error 500
        if not product:
            return Response({"error": "Producto no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        ProductService.delete_product(product)
        return Response({"message": "Producto desactivado (borrado lógico)"}, status=status.HTTP_200_OK)

# Nueva vista para recuperar productos
class ProductRestoreView(APIView):
    def post(self, request, pk):
        product = ProductService.get_product_by_id(pk)
        if not product:
            return Response({"error": "No existe el registro para restaurar"}, status=status.HTTP_404_NOT_FOUND)
        
        ProductService.restore_product(product)
        return Response(ProductSerializer(product).data, status=status.HTTP_200_OK)
    
