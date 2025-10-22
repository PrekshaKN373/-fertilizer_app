from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import SoilTestForm  # ✅ correct
import requests
from django.shortcuts import render
from django.conf import settings

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import SoilTestForm
from django.conf import settings
import requests

@login_required
def home(request):
    return render(request, 'recommendations/home.html')


# -------------------------
# Recommendation Form Page
# -------------------------
@login_required
def recommendation_view(request):
    if request.method == 'POST':
        form = SoilTestForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data.copy()

            # Convert Decimal fields to float for JSON/session storage
            if 'ph' in data and data['ph'] is not None:
                data['ph'] = float(data['ph'])
            if 'moisture' in data and data['moisture'] is not None:
                data['moisture'] = float(data['moisture'])

            request.session['recommend_data'] = data
            return redirect('recommendation_result')
    else:
        form = SoilTestForm()

    return render(request, 'recommendations/recommendation.html', {'form': form})


# -------------------------
# Recommendation Result Page
# -------------------------
@login_required
def recommendation_result(request):
    data = request.session.get('recommend_data')
    if not data:
        return redirect('recommendation')  # Prevent direct access without form

    crop_name = data.get('crop', '').strip()
    n = data.get('nitrogen') or 0
    p = data.get('phosphorus') or 0
    k = data.get('potassium') or 0
    ph_val = data.get('ph') or 7.0
    moisture = data.get('moisture') or 0

    rec = []
    fertilizer_suggestions = {
        "rice": ["Urea", "DAP", "MOP"],
        "wheat": ["Ammonium Sulphate", "SSP", "Potash"],
        "cotton": ["Urea", "Gypsum", "NPK 20:20:0"],
        "maize": ["Urea", "DAP", "MOP"],
        "sugarcane": ["Urea", "SSP", "MOP", "Zinc Sulphate"],
        "tomato": ["Urea", "Super Phosphate", "MOP"],
    }

    if n < 150:
        rec.append("💡 Apply Urea or Ammonium Nitrate to improve nitrogen levels.")
    if p < 20:
        rec.append("🧪 Add Single Super Phosphate (SSP) or DAP for phosphorus.")
    if k < 80:
        rec.append("🌿 Use Muriate of Potash (MOP) to boost potassium.")
    if ph_val < 6.0:
        rec.append("⚠️ Soil is acidic — apply lime to neutralize acidity.")
    elif ph_val > 7.5:
        rec.append("⚠️ Soil is alkaline — use sulfur or gypsum to lower pH.")
    if moisture < 20:
        rec.append("💧 Ensure proper irrigation — low moisture detected.")

    crop_key = crop_name.lower()
    if crop_key in fertilizer_suggestions:
        crop_ferts = ", ".join(fertilizer_suggestions[crop_key])
        rec.append(f"🌱 Recommended fertilizers for {crop_name.title()}: {crop_ferts}")

    if not rec:
        rec = ["✅ Soil seems balanced! Continue current fertilization and monitor growth."]

    result = {'crop': crop_name, 'recommendations': rec}
    return render(request, 'recommendations/recommendation_result.html', {'result': result})


@login_required
def season_wise(request):
    crops = [
        {
            'name': 'Kharif',
            'months': 'June - October',
            'examples': 'Rice, Maize, Cotton, Soybean',
            'description': 'Sown at the beginning of monsoon season and harvested at the end of monsoon.',
            'tips': [
                'Ensure sufficient water supply during monsoon.',
                'Use fertilizers suitable for heavy rainfall crops.'
            ]
        },
        {
            'name': 'Rabi',
            'months': 'October - March',
            'examples': 'Wheat, Barley, Mustard, Gram',
            'description': 'Sown after monsoon and harvested in spring.',
            'tips': [
                'Irrigation may be required as rainfall is low.',
                'Best suited for cooler climates.'
            ]
        },
        {
            'name': 'Zaid',
            'months': 'March - June',
            'examples': 'Cucumber, Watermelon, Muskmelon, Pumpkin',
            'description': 'Short-season crops grown between Rabi and Kharif.',
            'tips': [
                'Requires warm and sunny weather.',
                'Irrigation is essential for growth.'
            ]
        }
    ]
    return render(request, 'recommendations/season_wise.html', {'crops': crops})


@login_required
def soil_type(request):
    soils = [
        {
            'type': 'Alluvial',
            'description': 'Found in river plains, very fertile and suitable for most crops.',
            'crops': 'Wheat, Rice, Sugarcane, Cotton',
            'tips': [
                'Good for rice and wheat rotation.',
                'Ensure proper irrigation during dry seasons.'
            ]
        },
        {
            'type': 'Black',
            'description': 'Rich in clay, retains moisture, ideal for cotton cultivation.',
            'crops': 'Cotton, Millets, Soybean',
            'tips': [
                'Avoid waterlogging.',
                'Best cultivated during Kharif season.'
            ]
        },
        {
            'type': 'Red',
            'description': 'Well-drained, rich in iron, suitable for dry crops.',
            'crops': 'Millets, Pulses, Groundnut',
            'tips': [
                'Add organic matter to improve fertility.',
                'Good for drought-resistant crops.'
            ]
        }
    ]
    return render(request, 'recommendations/soil_type.html', {'soils': soils})


from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .crop_details import crops

@login_required
def crop_guide(request):
    crop_types = ["Vegetable", "Fruit", "Flower"]
    return render(request, 'recommendations/crop_guide.html', {
        'crops': crops,
        'crop_types': crop_types
    })

def weather_view(request):
    city = request.GET.get('city', 'Bangalore')  # default city
    API_KEY = settings.OPENWEATHER_API_KEY
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    weather_data = None
    error = None

    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code == 200:
            weather_data = {
                'city': data['name'],
                'temperature': data['main']['temp'],
                'description': data['weather'][0]['description'].title(),
                'icon': data['weather'][0]['icon'],
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
            }
        else:
            error = data.get('message', 'City not found or API error.')

    except Exception as e:
        error = "Error fetching weather data: " + str(e)

    return render(request, 'recommendations/weather.html', {
        'weather': weather_data,
        'error': error
    })



from .models import Agriculturist
from .forms import AgriculturistForm

def agriculturists_view(request):
    agriculturists = Agriculturist.objects.order_by('-date_joined')

    if request.method == 'POST':
        form = AgriculturistForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('agriculturists')
    else:
        form = AgriculturistForm()

    return render(request, 'recommendations/agriculturists.html', {
        'agriculturists': agriculturists,
        'form': form
    })


from django.shortcuts import render
from .models import Testimonial

def home(request):
    testimonials = Testimonial.objects.all().order_by('-created_at')
    return render(request, 'recommendations/home.html', {'testimonials': testimonials})


