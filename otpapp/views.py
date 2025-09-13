from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Count
from drf_yasg.utils import swagger_auto_schema
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken

from .models import *
from .serializers import *
from .make_token import get_tokens_for_user
from .permission import IsAdminPermission
from otpapp.paginition import CustomPagination


class SendOTPView(APIView):
    @swagger_auto_schema(request_body=SentSmsSerializer)
    def post(self, request):
        serializer = SentSmsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data.get("phone_number")
        otp_obj, created = PhoneOTP.objects.get_or_create(phone_number=phone)
        code = otp_obj.generate_otp()
        print(f"OTP yuborildi: {code}")

        return Response({"message": "OTP yuborildi"}, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    @swagger_auto_schema(request_body=VerifyOTPSerializer)
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        otp_obj = serializer.validated_data["otp_obj"]
        otp_obj.is_verified = True
        otp_obj.save()

        return Response({"message": "OTP tasdiqlandi"}, status=status.HTTP_200_OK)


class StaffRegister(APIView):
    @swagger_auto_schema(request_body=UserSerializer)
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        phone = data['phone_number']
        try:
            otp_obj = PhoneOTP.objects.get(phone_number=phone)
        except PhoneOTP.DoesNotExist:
            return Response({"error": "Bu telefon raqam uchun OTP yuborilmagan"}, status=status.HTTP_400_BAD_REQUEST)

        if not otp_obj.is_verified:
            return Response({"error": "Telefon raqam OTP orqali tasdiqlanmagan"}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(phone_number=phone).exists():
            return Response({"error": "Bu raqam bilan foydalanuvchi allaqachon mavjud"}, status=status.HTTP_400_BAD_REQUEST)

        User.objects.create_user(phone_number=phone, password=data['password'])
        otp_obj.delete()

        return Response(data=serializer.data, status=status.HTTP_201_CREATED)


class LoginUser(APIView):
    @swagger_auto_schema(request_body=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data.get('phone_number')
        password = serializer.validated_data.get('password')

        user = get_object_or_404(User, phone_number=phone)
        if not user.check_password(password):
            return Response({"error": "Parol noto‘g‘ri"}, status=status.HTTP_400_BAD_REQUEST)

        token = get_tokens_for_user(user)
        return Response(data=token, status=status.HTTP_200_OK)


# ------------------ Actor & Movie ------------------
class ActorViewSet(viewsets.ModelViewSet):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializers
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination


class MovieViewSet(viewsets.ModelViewSet):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializers
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    @action(detail=True, methods=['POST'])
    def add_actor(self, request, pk=None):
        actor_id = request.data.get('actor_id')
        movie = self.get_object()
        movie.actor.add(actor_id)
        serializer = MovieSerializers(movie)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['DELETE'])
    def remove_actor(self, request, pk=None):
        actor_id = request.data.get('actor_id')
        movie = self.get_object()
        movie.actor.remove(actor_id)
        serializer = MovieSerializers(movie)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['GET'])
    def list_actors(self, request, pk=None):
        movie = self.get_object()
        serializer = ActorSerializers(movie.actor.all(), many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MoviesByYearView(APIView):
    def get(self, request, year):
        movies = Movie.objects.filter(year=year)
        serializer = MovieSerializers(movies, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MoviesByYearRangeView(APIView):
    def get(self, request):
        start = request.query_params.get("start")
        end = request.query_params.get("end")

        if not start or not end:
            return Response({"error": "start va end yillarni kiriting"}, status=status.HTTP_400_BAD_REQUEST)

        movies = Movie.objects.filter(year__range=(start, end))
        serializer = MovieSerializers(movies, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MoviesWithLessActorsView(APIView):
    def get(self, request):
        movies = Movie.objects.annotate(actor_count=Count('actor')).filter(actor_count__lt=3)
        serializer = MovieSerializers(movies, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

