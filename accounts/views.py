from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from .serializers import UserSerializer, SignUpSerializer, LoginSerializer, OrganizationSerializer
from .permissions import IsOrgAdmin

# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def signup_view(request):
    serializer = SignUpSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    user = serializer.save()

    return Response(
        {
            "message": "Account Created",
            "user": UserSerializer(user).data
        },
        status=status.HTTP_201_CREATED
    )
# Create your views here.

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
        
    if serializer.is_valid():
        user = serializer.validated_data['user']
         # Create or get token
        token, created = Token.objects.get_or_create(user=user)
        if user.organization:
            organization = user.organization
        else:
            organization = None       
                
        response_data = {
                    'success': True,
                    'message': 'Login successful',
                    'user': UserSerializer(user).data,
                    'token': token.key,
                    'organization': OrganizationSerializer(organization).data if organization else None
                }
        return Response(response_data, status=status.HTTP_200_OK)
            
    return Response(
                {
                    'success': False,
                    'message': 'Login failed',
                    'errors': serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

@api_view(["POST"])
@permission_classes([IsAuthenticated, IsOrgAdmin])
def create_organization(request):
    user = request.user

    if user.organization is not None:
        return Response(
            {"detail": "Organization already exists for this user"},
            status=status.HTTP_400_BAD_REQUEST
        )

    serializer = OrganizationSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    organization = serializer.save()

    user.organization = organization
    user.save(update_fields=["organization"])

    return Response(
        {
            "message": "Organization created successfully",
            "organization": OrganizationSerializer(organization).data
        },
        status=status.HTTP_201_CREATED
    )