from rest_framework import generics
from rest_framework.exceptions import APIException
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from audit.utils import log
from .models import Profile, User
from .permissions import IsAdminRole
from .serializers import RegisterSerializer, ProfileSerializer


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user = serializer.save()
        log('register', request=self.request, user=user, detail='username ' + user.username)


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
        log('profile_updated', request=request, detail='fields ' + ','.join(serializer.validated_data.keys()))
        return Response(self.data(profile))


class ThrottledLoginView(TokenObtainPairView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request, *args, **kwargs):
        username = str(request.data.get('username', ''))[:100]
        try:
            response = super().post(request, *args, **kwargs)
        except APIException:
            log('login_failed', request=request, detail='username ' + username)
            raise
        user = User.objects.filter(username=username).first()
        log('login_success', request=request, user=user, detail='username ' + username)
        return response