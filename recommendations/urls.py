from django.urls import path
from . import views
from django.urls import path, include
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('', views.home, name='home'),

    path('season-wise/', views.season_wise, name='season_wise'),
    path('soil-type/', views.soil_type, name='soil_type'),
    path('crop-guide/', views.crop_guide, name='crop_guide'),
    path('weather/', views.weather_view, name='weather'),

    path('', views.home, name='home'),
    path('recommend/', views.recommendation_view, name='recommendation'),
    path('recommend/result/', views.recommendation_result, name='recommendation_result'),

    path('agriculturists/', views.agriculturists_view, name='agriculturists'),

 

     

]
