from django.urls import path,include
from .views import *
from rest_framework.routers import DefaultRouter
from home.views import CourseViewSet

router= DefaultRouter()
router.register('courses',CourseViewSet)

urlpatterns = [
path('register/', RegisterAPIView.as_view()),
path('login/',LoginAPIView.as_view() ),
path('user/', UserAPIView.as_view()),
path('logout/',LogoutAPIView.as_view()),

path("api/", include (router.urls))
]


