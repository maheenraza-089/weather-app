import streamlit as st
import requests
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")

# --- API Functions ---
def get_coordinates(city_name):
    """Converts City Name to Lat/Lon using Geocoding API with error handling"""
    # Ensure the city name isn't just whitespace
    if not city_name.strip():
        return None, None, None
        
    url = f"http://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit=1&appid={API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        # Check if the list is NOT empty
        if isinstance(data, list) and len(data) > 0:
            return data[0]['lat'], data[0]['lon'], data[0]['name']
        else:
            return None, None, None
            
    except Exception as e:
        st.error(f"Error connecting to API: {e}")
        return None, None, None
def get_weather_data(lat, lon):
    """Fetches current and forecast data"""
    # Current Weather
    current_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    # 5 Day / 3 Hour Forecast
    forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
    
    curr_res = requests.get(current_url).json()
    fore_res = requests.get(forecast_url).json()
    return curr_res, fore_res

# --- Streamlit UI ---
st.set_page_config(page_title="Weather Dashboard", page_icon="🌤️")
st.title("🌤️ Weather Dashboard")

city = st.text_input("Enter City Name", "Seattle")

if city:
    lat, lon, display_name = get_coordinates(city)
    
    if lat:
        current, forecast = get_weather_data(lat, lon)
        
        # 1. Current Weather Section
        st.header(f"Current Weather in {display_name}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Temperature", f"{current['main']['temp']}°C")
        col2.metric("Humidity", f"{current['main']['humidity']}%")
        col3.metric("Conditions", current['weather'][0]['description'].capitalize())

        # 2. Hourly/3-Hour Forecast
        st.subheader("Next 24 Hours (3-hour intervals)")
        h_cols = st.columns(8)
        for i, hour_data in enumerate(forecast['list'][:8]):
            with h_cols[i]:
                time = datetime.fromtimestamp(hour_data['dt']).strftime('%H:%M')
                st.write(f"**{time}**")
                st.write(f"{hour_data['main']['temp']}°")
                st.image(f"http://openweathermap.org/img/wn/{hour_data['weather'][0]['icon']}.png")

        # 3. Daily Forecast (Simplified from 3-hour data)
        st.subheader("5-Day Forecast")
        for i in range(0, len(forecast['list']), 8): # Steps of 8 (24 hours)
            day_data = forecast['list'][i]
            date = datetime.fromtimestamp(day_data['dt']).strftime('%A, %b %d')
            with st.expander(f"📅 {date}"):
                st.write(f"**Temp:** {day_data['main']['temp']}°C")
                st.write(f"**Weather:** {day_data['weather'][0]['description']}")
    else:
        st.error("City not found. Please check the spelling.")