from rest_framework.decorators import api_view
from rest_framework.response import Response
from app.models import *
from .serializers import *

@api_view(['GET'])
def getRoutes(request):
    routes = [
        'GET /api',
        'GET /api/products',
        'GET /api/products/:id',
    ]

    return Response(routes)

@api_view(['GET'])
def getProducts(request):
    products = Product.objects.all() # Comes first ahead of the serializer because through it, objects to be serialized are retrieved.
    serializer = ProductSerializer(products, many=True)

    return Response(serializer.data)

@api_view(['GET'])
def getProduct(request, pk):
    product = Product.objects.get(id=pk) # Comes first ahead of the serializer because through it, objects to be serialized are retrieved.
    serializer = ProductSerializer(product, many=False)

    return Response(serializer.data)