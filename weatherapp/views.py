from django.shortcuts import render
import requests

def home(request):
    weather_data = None
    forecast_list = []
    
    # URL ကနေ city သို့မဟုတ် lat/lon ကို ယူမယ်
    city = request.GET.get('city')
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')
    
    api_key = '63e50db898e7c985a04af69d2b240049' 
    
    # Search logic
    if lat and lon:
        current_url = f'http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric'
        forecast_url = f'http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric'
    elif city:
        current_url = f'http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric'
        forecast_url = f'http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric'
    else:
        # ဘာမှမရှာရသေးရင် ဒီတိုင်းပဲ ပြထားမယ်
        return render(request, 'index.html')

    try:
        curr_res = requests.get(current_url).json()
        fore_res = requests.get(forecast_url).json()
        
        if curr_res.get('cod') == 200:
            condition = curr_res['weather'][0]['main'].lower()
            myanmar_desc = {
                'clear': 'မိုးကောင်းကင် ကြည်လင်သာယာသည်',
                'clouds': 'တိမ်အနည်းငယ်ရှိသည်',
                'rain': 'မိုးရွာနေသည်',
                'thunderstorm': 'မိုးသက်လေပြင်း ကျနိုင်သည်',
                'drizzle': 'မိုးဖွဲရွာနေသည်',
                'mist': 'မြူဆိုင်းနေသည်',
                'haze': 'မှုန်ရီနေသည်',
                'smoke': 'မီးခိုးငွေ့များရှိသည်'
            }
            
            status = myanmar_desc.get(condition, curr_res['weather'][0]['description'])
            temp = curr_res['main']['temp']

            # Advice Logic
            if temp >= 35:
                advice = "🥵 နေပူချိန် အလွန်ပြင်းထန်သဖြင့် အပြင်မထွက်ပါနှင့်၊ ရေများများသောက်ပါ။"
            elif temp >= 28:
                advice = "☀️ နေပူချိန် အနည်းငယ် ပြင်းထန်သဖြင့် ရေများများ သောက်သုံးပါရန်။"
            elif temp <= 15:
                advice = "❄️ ရာသီဥတု အေးမြနေသဖြင့် အနွေးထည် ဝတ်ဆင်ပါရန်။"
            else:
                advice = "😊 ရာသီဥတု သာယာပြီး နေထိုင်ကောင်းသော အခြေအနေ ဖြစ်ပါသည်။"
            
            # ၃ ရက်စာ Forecast ယူခြင်း
            if fore_res.get('list'):
                for item in fore_res['list'][8:32:8]: 
                    forecast_list.append({
                        'day': item['dt_txt'].split(' ')[0],
                        'temp': round(item['main']['temp']),
                        'icon': item['weather'][0]['icon'],
                    })

            weather_data = {
                'city': curr_res['name'],
                'temperature': round(temp),
                'description': status,
                'icon': curr_res['weather'][0]['icon'],
                'humidity': curr_res['main']['humidity'],
                'wind': curr_res['wind']['speed'],
                'advice': advice,
                'forecasts': forecast_list
            }
        else:
            weather_data = {'error': 'ရှာဖွေမှု မအောင်မြင်ပါ၊ မြို့အမည် ပြန်စစ်ပေးပါ။'}
            
    except Exception as e:
        weather_data = {'error': f'နည်းပညာပိုင်းဆိုင်ရာ အမှားတစ်ခု ဖြစ်ပေါ်နေပါသည်'}

    return render(request, 'index.html', {'weather_data': weather_data})