from django.urls import path
from rest_framework.routers import DefaultRouter
from otpapp.views import *
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)



urlpatterns = [
    path('send-code/', SendOTPView.as_view(), name='send_code'),
    path('verify-code/', VerifyOTPView.as_view(), name='verify_code'),
    path('staffregist/', StaffRegister.as_view(), name='staff_register'),
    # path('api/token/', LoginUser.as_view(), name='token_obtain_pair'),
    # path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    # path('movies/year/<int:year>/', MoviesByYearView.as_view(), name='movies_by_year'),
    # path('movies/range/', MoviesByYearRangeView.as_view(), name='movies_by_year_range'),
    # path('movies/few-actors/', MoviesWithLessActorsView.as_view(), name='movies_few_actors'),
]
