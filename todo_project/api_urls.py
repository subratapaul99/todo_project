from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from tasks.api_views import TaskViewSet, CategoryViewSet
from accounts.api_views import RegisterView, MeView

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'categories', CategoryViewSet, basename='category')

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='api_register'),
    path('auth/login/', obtain_auth_token, name='api_login'),
    path('auth/me/', MeView.as_view(), name='api_me'),
    path('', include(router.urls)),
]
