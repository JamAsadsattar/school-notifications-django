from django.urls import path
from . import views

urlpatterns = [
    path('', views.show_all_notifications, name='show_all_notifications'),
    path('add/', views.add_notification, name='add_notification'),
    path('update/<int:pk>/', views.update_notification, name='update_notification'),
    path('delete/<int:pk>/', views.delete_notification, name='delete_notification'),
    path('register/', views.register_user, name='register_user'),
    path('reset-password/', views.direct_password_reset, name='direct_password_reset'),

]