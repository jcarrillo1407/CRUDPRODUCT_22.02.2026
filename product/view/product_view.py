"""
product_view.py

Este módulo define las vistas API para la gestión de productos.
Incluye:

- Listado y creación de productos
- Actualización total (PUT)
- Actualización parcial (PATCH)
- Borrado lógico (DELETE)
- Restauración de productos inactivos

Se implementa validación manual del parámetro pk para:

✔ Evitar errores 500
✔ Retornar 400 cuando el ID no es válido
✔ Mantener control completo sobre las respuestas
✔ No exponer información interna del framework

Autor: Jorge Carrillo
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ..model.serializers import ProductSerializer
from product.service.product_service import ProductService


class ProductListCreateView(APIView):
    """
    Vista para:
    - Listar productos (GET)
    - Crear productos (POST)

    Permite incluir productos inactivos mediante:
    ?show_inactive=true
    """

    def get(self, request):
        """
        GET /products/

        Parámetros opcionales:
        - show_inactive=true → incluye productos inactivos

        Retorna:
        - 200 OK con lista de productos
        """

        show_inactive = (
            request.query_params.get("show_inactive", "false").lower() == "true"
        )

        products = ProductService.list_products(active_only=not show_inactive)
        serializer = ProductSerializer(products, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """
        POST /products/

        Crea un nuevo producto.

        Validaciones:
        - price >= 0
        - stock >= 0

        Retorna:
        - 201 Created si es exitoso
        - 400 Bad Request si datos inválidos
        """

        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = ProductService.create_product(**serializer.validated_data)

        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_201_CREATED
        )


class ProductDetailView(APIView):
    """
    Vista para:
    - Actualización completa (PUT)
    - Actualización parcial (PATCH)
    - Eliminación lógica (DELETE)

    Seguridad implementada:
    - Validación manual de pk
    - Retorno 400 si pk no es numérico
    - Retorno 404 si el producto no existe
    """

    # ---------------------------------------------------------
    # Método interno de validación del ID
    # ---------------------------------------------------------

    def _validate_pk(self, pk):
        """
        Valida que el pk recibido sea un número entero válido.

        Retorna:
        - Response 400 si es inválido
        - None si es válido
        """
        if not str(pk).isdigit():
            return Response(
                {"error": "ID inválido. Debe ser un número entero."},
                status=status.HTTP_400_BAD_REQUEST
            )
        return None

    # ---------------------------------------------------------
    # PUT - Actualización completa
    # ---------------------------------------------------------

    def put(self, request, pk):
        """
        PUT /products/{id}/

        Reemplaza completamente el recurso.

        Retorna:
        - 200 OK si se actualiza correctamente
        - 400 si ID inválido
        - 404 si producto no existe
        """

        # Validar ID
        error = self._validate_pk(pk)
        if error:
            return error

        pk = int(pk)

        product = ProductService.get_product_by_id(pk, active_only=True)
        if not product:
            return Response(
                {"error": "Producto no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductSerializer(product, data=request.data)
        serializer.is_valid(raise_exception=True)

        updated_product = ProductService.update_product(
            product,
            **serializer.validated_data
        )

        return Response(
            ProductSerializer(updated_product).data,
            status=status.HTTP_200_OK
        )

    # ---------------------------------------------------------
    # PATCH - Actualización parcial
    # ---------------------------------------------------------

    def patch(self, request, pk):
        """
        PATCH /products/{id}/

        Actualiza parcialmente el recurso.

        Retorna:
        - 200 OK si se actualiza
        - 400 si ID inválido
        - 404 si producto no existe
        """

        error = self._validate_pk(pk)
        if error:
            return error

        pk = int(pk)

        product = ProductService.get_product_by_id(pk, active_only=True)
        if not product:
            return Response(
                {"error": "Producto no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductSerializer(product, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        updated_product = ProductService.update_product(
            product,
            **serializer.validated_data
        )

        return Response(
            ProductSerializer(updated_product).data,
            status=status.HTTP_200_OK
        )

    # ---------------------------------------------------------
    # DELETE - Borrado lógico
    # ---------------------------------------------------------

    def delete(self, request, pk):
        """
        DELETE /products/{id}/

        Realiza borrado lógico (is_active=False).

        Retorna:
        - 200 OK si se desactiva
        - 400 si ID inválido
        - 404 si producto no existe
        """

        error = self._validate_pk(pk)
        if error:
            return error

        pk = int(pk)

        product = ProductService.get_product_by_id(pk)
        if not product:
            return Response(
                {"error": "Producto no encontrado"},
                status=status.HTTP_404_NOT_FOUND
            )

        ProductService.delete_product(product)

        return Response(
            {"message": "Producto desactivado correctamente"},
            status=status.HTTP_200_OK
        )


class ProductRestoreView(APIView):
    """
    Vista para restaurar productos desactivados.

    POST /products/{id}/restore/
    """

    def post(self, request, pk):
        """
        Restaura un producto previamente desactivado.

        Retorna:
        - 200 OK si se restaura
        - 400 si ID inválido
        - 404 si producto no existe
        """

        if not str(pk).isdigit():
            return Response(
                {"error": "ID inválido. Debe ser un número entero."},
                status=status.HTTP_400_BAD_REQUEST
            )

        pk = int(pk)

        product = ProductService.get_product_by_id(pk)
        if not product:
            return Response(
                {"error": "No existe el registro para restaurar"},
                status=status.HTTP_404_NOT_FOUND
            )

        ProductService.restore_product(product)

        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_200_OK
        )
        
        