from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .permissions import IsAdminRole
from .serializers import RegisterSerializer
from .serializers import RegisterSerializer, ProfileSerializer
from .models import Profile
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            'username': user.username,
            'email': user.email,
            'role': user.role,
        })

    

class AdminOnlyView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response({'message': 'Welcome, admin!'})

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def data(self, profile):
        return {
            'phone': profile.get_field('phone'),
            'nid': profile.get_field('nid'),
            'emergency': profile.get_field('emergency'),
        }

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return Response(self.data(profile))

    def put(self, request):
        serializer = ProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile, _ = Profile.objects.get_or_create(user=request.user)
        for key, value in serializer.validated_data.items():
            profile.set_field(key, value)
        profile.save()
        return Response(self.data(profile))
    
class ThrottledLoginView(TokenObtainPairView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'