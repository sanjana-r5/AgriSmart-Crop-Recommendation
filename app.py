from google import genai
import os
from io import BytesIO
from datetime import datetime

import streamlit as st
import pandas as pd
import joblib
import requests
import database

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from openpyxl import Workbook


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AgriSmart | Smart Agriculture",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# LOAD CSS
# =====================================================

def load_css(file_name):

    if os.path.exists(file_name):

        with open(file_name, encoding="utf-8") as file:
            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )

    else:
        st.warning("style.css file not found.")


load_css("style.css")


# =====================================================
# DATABASE INITIALIZATION
# =====================================================

database.create_table()


# =====================================================
# LOAD MACHINE LEARNING MODEL
# =====================================================

MODEL_PATH = "models/crop_model.pkl"

try:

    model = joblib.load(MODEL_PATH)

except Exception as error:

    model = None
    st.error(f"Unable to load ML model: {error}")


# =====================================================
# KARNATAKA DISTRICT COORDINATES
# =====================================================

district_coordinates = {

    "Bengaluru": (12.9716, 77.5946),
    "Mysuru": (12.2958, 76.6394),
    "Davangere": (14.4644, 75.9218),
    "Chikkamagaluru": (13.3161, 75.7720),
    "Shivamogga": (13.9299, 75.5681),
    "Hassan": (13.0072, 76.0962),
    "Mandya": (12.5221, 76.9009),
    "Tumakuru": (13.3379, 77.1173),
    "Belagavi": (15.8497, 74.4977),
    "Dharwad": (15.4589, 75.0078),
    "Ballari": (15.1394, 76.9214),
    "Raichur": (16.2076, 77.3463),
    "Kalaburagi": (17.3297, 76.8343),
    "Vijayapura": (16.8302, 75.7100),
    "Bagalkot": (16.1691, 75.6615),
    "Udupi": (13.3409, 74.7421),
    "Dakshina Kannada": (12.9141, 74.8560),
    "Uttara Kannada": (14.8182, 74.1416),
    "Kodagu": (12.3375, 75.8069),
    "Kolar": (13.1357, 78.1326),
    "Chitradurga": (14.2251, 76.3980),
    "Chamarajanagar": (11.9261, 76.9437),
    "Ramanagara": (12.7150, 77.2810),
    "Koppal": (15.3500, 76.1500),
    "Gadag": (15.4167, 75.6167),
    "Haveri": (14.7951, 75.3991),
    "Yadgir": (16.7700, 77.1300),
    "Bidar": (17.9104, 77.5199),
    "Vijayanagara": (15.3350, 76.4600),
    "Chikkaballapur": (13.4355, 77.7315),
    "Bengaluru Rural": (13.2257, 77.5750)
}


# =====================================================
# CROP INFORMATION
# =====================================================

crop_information = {

    "rice": {
        "icon": "🌾",
        "season": "Kharif",
        "soil": "Clayey and loamy soil",
        "water": "High",
        "description": "Rice is an important food crop requiring warm climatic conditions and sufficient water."
    },

    "maize": {
        "icon": "🌽",
        "season": "Kharif and Rabi",
        "soil": "Well-drained loamy soil",
        "water": "Moderate",
        "description": "Maize is a cereal crop used for food, animal feed and industrial purposes."
    },

    "coconut": {
        "icon": "🥥",
        "season": "Perennial",
        "soil": "Sandy loam and laterite soil",
        "water": "Moderate to high",
        "description": "Coconut is an important plantation crop grown in tropical regions."
    },

    "coffee": {
        "icon": "☕",
        "season": "Perennial",
        "soil": "Well-drained loamy and laterite soil",
        "water": "Moderate to high",
        "description": "Coffee is a plantation crop widely grown in Karnataka hill regions."
    },

    "cotton": {
        "icon": "☁️",
        "season": "Kharif",
        "soil": "Black cotton soil",
        "water": "Moderate",
        "description": "Cotton is an important commercial fibre crop."
    }
}


# =====================================================
# WEATHER FUNCTIONS
# =====================================================

def get_weather(district):

    try:

        latitude, longitude = district_coordinates[district]

        url = "https://api.open-meteo.com/v1/forecast"

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m",
            "daily": "precipitation_sum",
            "forecast_days": 1,
            "timezone": "auto"
        }

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return {
            "temperature": data["current"]["temperature_2m"],
            "humidity": data["current"]["relative_humidity_2m"],
            "rainfall": data["daily"]["precipitation_sum"][0]
        }

    except Exception as error:

        st.error(f"Weather service error: {error}")
        return None


def get_weather_forecast(district):

    try:

        latitude, longitude = district_coordinates[district]

        url = "https://api.open-meteo.com/v1/forecast"

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "apparent_temperature,wind_speed_10m,weather_code"
            ),
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,precipitation_sum,"
                "precipitation_probability_max"
            ),
            "forecast_days": 7,
            "timezone": "auto"
        }

        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        current = data["current"]
        daily = data["daily"]

        current_weather = {
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "feels_like": current["apparent_temperature"],
            "wind": current["wind_speed_10m"],
            "code": current["weather_code"]
        }

        forecast = pd.DataFrame({

            "Date": daily["time"],

            "Maximum Temperature (°C)":
                daily["temperature_2m_max"],

            "Minimum Temperature (°C)":
                daily["temperature_2m_min"],

            "Rainfall (mm)":
                daily["precipitation_sum"],

            "Rain Probability (%)":
                daily["precipitation_probability_max"]

        })

        return current_weather, forecast

    except Exception as error:

        st.error(f"Unable to fetch forecast: {error}")
        return None, None


def get_weather_description(code):

    descriptions = {

        0: "☀️ Clear Sky",
        1: "🌤️ Mainly Clear",
        2: "⛅ Partly Cloudy",
        3: "☁️ Overcast",
        45: "🌫️ Fog",
        48: "🌫️ Fog",
        51: "🌦️ Drizzle",
        53: "🌦️ Drizzle",
        55: "🌧️ Heavy Drizzle",
        61: "🌧️ Light Rain",
        63: "🌧️ Rain",
        65: "🌧️ Heavy Rain",
        71: "🌨️ Snow",
        80: "🌦️ Rain Showers",
        81: "🌧️ Rain Showers",
        82: "⛈️ Heavy Showers",
        95: "⛈️ Thunderstorm"
    }

    return descriptions.get(code, "🌤️ Weather information")


# =====================================================
# PDF REPORT FUNCTION
# =====================================================

def create_pdf(dataframe, title):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(title, styles["Title"])
    )

    elements.append(Spacer(1, 20))

    table_data = [
        [str(column) for column in dataframe.columns]
    ]

    for _, row in dataframe.iterrows():

        table_data.append([
            str(value) for value in row.tolist()
        ])

    table = Table(
        table_data,
        repeatRows=1
    )

    table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.darkgreen),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

        ("ALIGN", (0, 0), (-1, -1), "LEFT"),

        ("FONTSIZE", (0, 0), (-1, -1), 8),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),

        ("TOPPADDING", (0, 0), (-1, -1), 8)

    ]))

    elements.append(table)

    document.build(elements)

    buffer.seek(0)

    return buffer


# =====================================================
# EXCEL REPORT FUNCTION
# =====================================================

def create_excel(dataframe, sheet_name="Report"):

    buffer = BytesIO()

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl"
    ) as writer:

        dataframe.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name
        )

    buffer.seek(0)

    return buffer


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

st.sidebar.markdown(
    """
    <div style="text-align:center;padding:15px 5px;">
        <div style="font-size:45px;">🌱</div>
        <h2 style="color:#ffffff;">AgriSmart</h2>
        <p style="color:#d7e8d8;">Smart Agriculture Platform</p>
    </div>
    """,
    unsafe_allow_html=True
)

page = st.sidebar.radio(

    "MAIN MENU",

    [
        "🏠 Home",
        "🌦️ Weather Dashboard",
        "🌱 Crop Recommendation",
        "🌾 Crop Information",
        "🧪 Soil Health Analysis",
        "📜 Recommendation History",
        "🤖 AI Farming Assistant",
        "ℹ️ About Project"
    ]

)

st.sidebar.markdown("---")

st.sidebar.caption(
    "🌿 Smart Farming | Karnataka"
)
# --------------------------------------------------
# AI FARMING ASSISTANT
# --------------------------------------------------

if page == "🤖 AI Farming Assistant":

    st.markdown("## 🤖 AI Farming Assistant")
    st.markdown("### 🌐 Select Language")

    language = st.selectbox(
    "Choose your preferred language",
    ["English", "ಕನ್ನಡ (Kannada)"]
)
    
    # LANGUAGE INSTRUCTIONS
    if language == "ಕನ್ನಡ (Kannada)":

        language_instruction = """
        ನೀವು ಕರ್ನಾಟಕದ ರೈತರಿಗೆ ಸಹಾಯ ಮಾಡುವ AI ಕೃಷಿ ಸಹಾಯಕರಾಗಿದ್ದೀರಿ.
        ಎಲ್ಲಾ ಪ್ರಶ್ನೆಗಳಿಗೆ ಸರಳವಾದ ಕನ್ನಡ ಭಾಷೆಯಲ್ಲಿ ಉತ್ತರಿಸಿ.
        ಬೆಳೆಗಳು, ಮಣ್ಣು, ಗೊಬ್ಬರ, ನೀರಾವರಿ ಮತ್ತು ಕೃಷಿ ಪದ್ಧತಿಗಳ ಬಗ್ಗೆ ವಿವರಿಸಿ.
        ರೈತರಿಗೆ ಅರ್ಥವಾಗುವ ರೀತಿಯಲ್ಲಿ ಉತ್ತರಿಸಿ.
        """

    else:

        language_instruction = """
        You are an AI farming assistant for Karnataka farmers.
        Answer all questions in simple English.
        Explain crops, soil, fertilizers, irrigation and farming practices.
        Use simple farmer-friendly language.
        """

    st.write(
        "Ask questions about crops, soil, irrigation, "
        "fertilizers, weather and farming practices."
    )

    st.info("Your AI farming assistant is powered by Google Gemini.")

    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


    # Get user question
    user_question = st.chat_input("Ask your farming question...")

    if user_question:

        st.session_state.messages.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        try:
            api_key = st.secrets["GEMINI_API_KEY"]

            client = genai.Client(api_key=api_key)

            # Prepare conversation context
            conversation = """
            You are AgriSmart AI Farming Assistant.

            Help farmers with:
            - Crop selection
            - Karnataka agriculture
            - Soil health
            - Irrigation
            - Fertilizer guidance
            - Crop diseases and prevention
            - Seasonal farming practices

            Give simple, practical answers.
            Do not invent weather readings or soil test results.
            Explain when local expert advice or soil testing is needed.
            """

            for message in st.session_state.messages:
                conversation += (
                    f"\n{message['role'].upper()}: "
                    f"{message['content']}"
                )

            with st.chat_message("assistant"):

                with st.spinner("AgriSmart AI is thinking..."):

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=conversation
                    )

                    answer = response.text or "No response received."

                    st.markdown(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:

            error_message = str(e)

            if "503" in error_message or "UNAVAILABLE" in error_message:

                st.warning(
                    "Gemini AI is temporarily busy. "
                    "Please wait a moment and try again."
                )

            else:

                st.error(f"Unable to connect to Gemini: {e}")

    # Clear Chat
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()


# =====================================================
# HOME PAGE
# =====================================================

if page == "🏠 Home":

    st.markdown(
        """
        <div class="hero-card">
            <h1>🌱 Grow Smarter with AgriSmart</h1>
            <p>
                Discover suitable crops using machine learning,
                soil information and local weather conditions.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    history = database.get_recommendations()

    total_recommendations = len(history)

    total_districts = (
        history["district"].nunique()
        if not history.empty else 0
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="dashboard-icon">🌱</div>
                <div class="dashboard-number">
                    {total_recommendations}
                </div>
                <div class="dashboard-label">
                    Total Recommendations
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <div class="dashboard-card">
                <div class="dashboard-icon">🌾</div>
                <div class="dashboard-number">5</div>
                <div class="dashboard-label">
                    Crops Supported by Current Model
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            f"""
            <div class="dashboard-card">
                <div class="dashboard-icon">📍</div>
                <div class="dashboard-number">
                    {total_districts}
                </div>
                <div class="dashboard-label">
                    Districts in Saved History
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        "### 🌿 Explore AgriSmart"
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            """
            <div class="section-card">
                <h3>🌱 Crop Recommendation</h3>
                <p>
                    Get top crop suggestions using the
                    machine learning model.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="section-card">
                <h3>🧪 Soil Health</h3>
                <p>
                    Understand soil nutrient values
                    and pH information.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <div class="section-card">
                <h3>🌦️ Weather Dashboard</h3>
                <p>
                    Explore current weather and
                    seven-day forecast information.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="section-card">
                <h3>📜 Recommendation History</h3>
                <p>
                    View previously saved crop
                    recommendations.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


# =====================================================
# WEATHER DASHBOARD
# =====================================================

if page == "🌦️ Weather Dashboard":

    st.title("🌦️ Smart Weather Dashboard")

    st.write(
        "Explore live weather conditions and the seven-day forecast."
    )

    district = st.selectbox(
        "Select Karnataka District",
        list(district_coordinates.keys()),
        key="weather_district"
    )

    if st.button(
        "🌤️ Get Weather Forecast",
        type="primary"
    ):

        current, forecast = get_weather_forecast(district)

        if current is not None:

            st.session_state.weather_dashboard_current = current

            st.session_state.weather_dashboard_forecast = forecast

            st.session_state.weather_dashboard_district = district

    if (
        "weather_dashboard_forecast" in st.session_state
        and st.session_state.weather_dashboard_district == district
    ):

        current = st.session_state.weather_dashboard_current

        forecast = st.session_state.weather_dashboard_forecast

        st.markdown("---")

        st.markdown("### 📍 Current Weather")

        st.caption(
            get_weather_description(current["code"])
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Temperature",
            f"{current['temperature']} °C"
        )

        col2.metric(
            "Humidity",
            f"{current['humidity']}%"
        )

        col3.metric(
            "Feels Like",
            f"{current['feels_like']} °C"
        )

        col4.metric(
            "Wind Speed",
            f"{current['wind']} km/h"
        )

        st.markdown("---")

        st.markdown("### 📅 Seven-Day Forecast")

        st.dataframe(
            forecast,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### 🌡️ Temperature Forecast")

        st.line_chart(
            forecast.set_index("Date")[
                [
                    "Maximum Temperature (°C)",
                    "Minimum Temperature (°C)"
                ]
            ]
        )

        st.markdown("### 🌧️ Rainfall Forecast")

        st.bar_chart(
            forecast.set_index("Date")["Rainfall (mm)"]
        )

        st.markdown("### ☔ Rain Probability")

        st.bar_chart(
            forecast.set_index("Date")["Rain Probability (%)"]
        )

        st.download_button(
            "📥 Download Weather Forecast CSV",
            data=forecast.to_csv(index=False),
            file_name="weather_forecast.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Select a district and click Get Weather Forecast."
        )


# =====================================================
# CROP RECOMMENDATION PAGE
# =====================================================

if page == "🌱 Crop Recommendation":

    st.title("🌱 Smart Crop Recommendation")

    st.write(
        "Find suitable crop suggestions using soil and weather information."
    )

    if model is None:

        st.error(
            "ML model not available. Check models/crop_model.pkl."
        )

    else:

        st.markdown("### 🌍 Farm Information")

        col1, col2 = st.columns(2)

        with col1:

            district = st.selectbox(
                "Select District",
                list(district_coordinates.keys()),
                key="recommendation_district"
            )

            soil_type = st.selectbox(
                "Soil Type",
                [
                    "Red Soil",
                    "Black Soil",
                    "Laterite Soil",
                    "Alluvial Soil",
                    "Sandy Soil",
                    "Clay Soil",
                    "Loamy Soil"
                ]
            )

        with col2:

            season = st.selectbox(
                "Select Season",
                ["Kharif", "Rabi", "Summer", "Perennial"]
            )

            irrigation = st.selectbox(
                "Irrigation Facility",
                [
                    "Rainfed",
                    "Canal Irrigation",
                    "Borewell",
                    "Drip Irrigation",
                    "Sprinkler Irrigation"
                ]
            )

        st.markdown("---")

        st.markdown("### 🧪 Recommendation Mode")

        mode = st.radio(
            "Choose your mode",
            [
                "Farmer-Friendly Mode",
                "Advanced Soil-Test Mode"
            ],
            horizontal=True
        )

        st.markdown("---")

        st.markdown("### 🌦️ Weather Information")

        if st.button("🌤️ Fetch Live Weather"):

            weather = get_weather(district)

            if weather is not None:

                st.session_state.rec_weather = weather

                st.session_state.rec_weather_district = district

                st.success("Weather information fetched successfully!")

        weather = st.session_state.get("rec_weather")

        if (
            weather is not None
            and st.session_state.get("rec_weather_district") == district
        ):

            default_temperature = float(weather["temperature"])

            default_humidity = float(weather["humidity"])

            default_rainfall = float(weather["rainfall"])

        else:

            default_temperature = 25.0

            default_humidity = 70.0

            default_rainfall = 100.0

        col1, col2, col3 = st.columns(3)

        with col1:

            temperature = st.number_input(
                "Temperature (°C)",
                min_value=0.0,
                max_value=60.0,
                value=default_temperature,
                key="rec_temperature"
            )

        with col2:

            humidity = st.number_input(
                "Humidity (%)",
                min_value=0.0,
                max_value=100.0,
                value=default_humidity,
                key="rec_humidity"
            )

        with col3:

            rainfall = st.number_input(
                "Rainfall (mm)",
                min_value=0.0,
                max_value=1000.0,
                value=default_rainfall,
                key="rec_rainfall"
            )

        st.markdown("---")

        if mode == "Farmer-Friendly Mode":

            st.markdown("### 🌿 Farmer-Friendly Inputs")

            st.info(
                "Demo soil values are used because actual soil-test "
                "measurements are not entered in this mode."
            )

            N = 50.0
            P = 50.0
            K = 50.0
            ph = 6.5

        else:

            st.markdown("### 🧪 Advanced Soil-Test Inputs")

            col1, col2, col3, col4 = st.columns(4)

            with col1:

                N = st.number_input(
                    "Nitrogen (N)",
                    0.0, 200.0, 50.0,
                    key="rec_n"
                )

            with col2:

                P = st.number_input(
                    "Phosphorus (P)",
                    0.0, 200.0, 50.0,
                    key="rec_p"
                )

            with col3:

                K = st.number_input(
                    "Potassium (K)",
                    0.0, 250.0, 50.0,
                    key="rec_k"
                )

            with col4:

                ph = st.number_input(
                    "Soil pH",
                    0.0, 14.0, 6.5,
                    step=0.1,
                    key="rec_ph"
                )

        st.markdown("---")

        if st.button(
            "🌱 Generate Crop Recommendation",
            type="primary",
            use_container_width=True
        ):

            try:

                input_data = pd.DataFrame(
                    [[N, P, K, temperature, humidity, ph, rainfall]],
                    columns=[
                        "N",
                        "P",
                        "K",
                        "temperature",
                        "humidity",
                        "ph",
                        "rainfall"
                    ]
                )

                prediction = model.predict(input_data)[0]

                probabilities = model.predict_proba(input_data)[0]

                results = pd.DataFrame({

                    "Crop": model.classes_,

                    "Model Score (%)": probabilities * 100

                })

                results = results.sort_values(
                    "Model Score (%)",
                    ascending=False
                ).head(3).reset_index(drop=True)

                recommended_crop = str(prediction).lower()

                st.session_state.latest_recommendation = results

                st.markdown("---")

                st.markdown("### 🏆 Recommended Crop")

                st.success(
                    f"Your recommended crop is: "
                    f"{recommended_crop.title()}"
                )

                st.markdown("### 🌾 Top 3 Crop Suggestions")

                cols = st.columns(3)

                for index, row in results.iterrows():

                    crop_name = str(row["Crop"]).lower()

                    score = row["Model Score (%)"]

                    icon = crop_information.get(
                        crop_name, {}
                    ).get("icon", "🌱")

                    with cols[index]:

                        st.markdown(
                            f"""
                            <div class="crop-card">
                                <div class="crop-icon">{icon}</div>
                                <div class="crop-name">{crop_name.title()}</div>
                                <h3>{score:.2f}%</h3>
                                <p>Model Score</p>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                st.caption(
                    "Model scores are classifier probabilities, "
                    "not actual crop success probabilities."
                )

                st.markdown("---")

                st.markdown("### 📊 Crop Score Comparison")

                st.bar_chart(
                    results.set_index("Crop")["Model Score (%)"]
                )

                st.markdown("---")

                st.markdown("### 🌾 Detailed Crop Comparison")

                comparison_records = []

                for _, row in results.iterrows():

                    crop_name = str(row["Crop"]).lower()

                    details = crop_information.get(
                        crop_name, {}
                    )

                    comparison_records.append({

                        "Crop": crop_name.title(),

                        "Model Score (%)": round(
                            row["Model Score (%)"], 2
                        ),

                        "Growing Season": details.get(
                            "season", "Information unavailable"
                        ),

                        "Suitable Soil": details.get(
                            "soil", "Information unavailable"
                        ),

                        "Water Requirement": details.get(
                            "water", "Information unavailable"
                        ),

                        "Description": details.get(
                            "description", "Information unavailable"
                        )

                    })

                comparison_df = pd.DataFrame(comparison_records)

                st.dataframe(
                    comparison_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("### 📈 Individual Model Scores")

                for _, row in comparison_df.iterrows():

                    st.write(
                        f"**{row['Crop']} — "
                        f"{row['Model Score (%)']}%**"
                    )

                    st.progress(
                        min(
                            max(
                                row["Model Score (%)"] / 100,
                                0.0
                            ),
                            1.0
                        )
                    )

                st.markdown("---")

                st.markdown("### 🧾 Input Summary")

                summary = pd.DataFrame({

                    "Parameter": [
                        "District",
                        "Mode",
                        "Nitrogen",
                        "Phosphorus",
                        "Potassium",
                        "Temperature",
                        "Humidity",
                        "Soil pH",
                        "Rainfall",
                        "Soil Type",
                        "Season",
                        "Irrigation"
                    ],

                    "Value": [
                        district,
                        mode,
                        N,
                        P,
                        K,
                        temperature,
                        humidity,
                        ph,
                        rainfall,
                        soil_type,
                        season,
                        irrigation
                    ]

                })

                st.dataframe(
                    summary,
                    use_container_width=True,
                    hide_index=True
                )

                # SAVE HISTORY

                history_record = {

                    "Date & Time": datetime.now().strftime(
                        "%d-%m-%Y %I:%M:%S %p"
                    ),

                    "District": district,

                    "Mode": mode,

                    "Recommended Crop": recommended_crop.title(),

                    "Temperature": temperature,

                    "Humidity": humidity,

                    "Rainfall": rainfall,

                    "Soil Type": soil_type,

                    "Season": season,

                    "Irrigation": irrigation

                }

                database.save_recommendation(history_record)

                st.success(
                    "✅ Recommendation saved permanently!"
                )

                st.markdown("---")

                st.warning(
                    "The current model supports only Rice, Maize, "
                    "Coconut, Coffee and Cotton. District, soil type, "
                    "season and irrigation are collected for context "
                    "but do not affect the ML prediction. "
                    "The Farmer-Friendly soil values are demo values. "
                    "Local agricultural validation is required."
                )

            except Exception as error:

                st.error(
                    f"Recommendation error: {error}"
                )


# =====================================================
# CROP INFORMATION PAGE
# =====================================================

if page == "🌾 Crop Information":

    st.title("🌾 Crop Information")

    st.write(
        "Explore information about crops supported by the current model."
    )

    st.markdown("### 🌱 Available Crops")

    cols = st.columns(3)

    crop_names = list(crop_information.keys())

    for index, crop_name in enumerate(crop_names):

        details = crop_information[crop_name]

        with cols[index % 3]:

            st.markdown(
                f"""
                <div class="crop-card">
                    <div class="crop-icon">{details['icon']}</div>
                    <div class="crop-name">{crop_name.title()}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("---")

    st.markdown("### 📖 Explore Crop Details")

    selected_crop = st.selectbox(
        "Select a crop",
        crop_names,
        format_func=lambda x: x.title(),
        key="crop_info_select"
    )

    details = crop_information[selected_crop]

    st.markdown(
        f"""
        <div class="section-card">
            <h2>{details['icon']} {selected_crop.title()}</h2>
            <p>{details['description']}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Growing Season", details["season"])

    col2.metric("Water Requirement", details["water"])

    col3.metric("Suitable Soil", details["soil"])


# =====================================================
# SOIL HEALTH ANALYSIS PAGE
# =====================================================

if page == "🧪 Soil Health Analysis":

    st.title("🧪 Soil Health Analysis")

    st.write(
        "Understand your soil nutrient values and pH."
    )

    st.markdown("### 🌱 Enter Soil Test Values")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        nitrogen = st.number_input(
            "Nitrogen (N)",
            0.0, 200.0, 50.0,
            key="health_n"
        )

    with col2:

        phosphorus = st.number_input(
            "Phosphorus (P)",
            0.0, 200.0, 50.0,
            key="health_p"
        )

    with col3:

        potassium = st.number_input(
            "Potassium (K)",
            0.0, 250.0, 50.0,
            key="health_k"
        )

    with col4:

        soil_ph = st.number_input(
            "Soil pH",
            0.0, 14.0, 6.5,
            step=0.1,
            key="health_ph"
        )

    st.markdown("---")

    if st.button(
        "🔍 Analyze Soil Health",
        type="primary",
        use_container_width=True
    ):

        def analyze_nutrient(value):

            if value < 20:

                return (
                    "Low",
                    "Check soil-test recommendations before applying nutrients."
                )

            elif value < 80:

                return (
                    "Moderate",
                    "Maintain balanced nutrient management."
                )

            else:

                return (
                    "High",
                    "Avoid unnecessary additional nutrient application."
                )

        def analyze_ph(value):

            if value < 5.5:

                return (
                    "Acidic",
                    "Check whether lime application is appropriate through a soil expert."
                )

            elif value <= 7.5:

                return (
                    "Near Neutral",
                    "Generally suitable pH for many crops."
                )

            else:

                return (
                    "Alkaline",
                    "Seek soil-test-based advice for pH management."
                )

        n_status, n_advice = analyze_nutrient(nitrogen)

        p_status, p_advice = analyze_nutrient(phosphorus)

        k_status, k_advice = analyze_nutrient(potassium)

        ph_status, ph_advice = analyze_ph(soil_ph)

        st.markdown("### 📊 Soil Analysis Results")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Nitrogen", n_status)

        col2.metric("Phosphorus", p_status)

        col3.metric("Potassium", k_status)

        col4.metric("Soil pH", ph_status)

        st.markdown("---")

        st.markdown("### 💡 Soil Improvement Suggestions")

        st.write(f"**Nitrogen:** {n_advice}")

        st.write(f"**Phosphorus:** {p_advice}")

        st.write(f"**Potassium:** {k_advice}")

        st.write(f"**Soil pH:** {ph_advice}")

        soil_result = pd.DataFrame({

            "Parameter": [
                "Nitrogen",
                "Phosphorus",
                "Potassium",
                "Soil pH"
            ],

            "Entered Value": [
                nitrogen,
                phosphorus,
                potassium,
                soil_ph
            ],

            "Status": [
                n_status,
                p_status,
                k_status,
                ph_status
            ]

        })

        st.markdown("### 📋 Soil Health Report")

        st.dataframe(
            soil_result,
            use_container_width=True,
            hide_index=True
        )

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "📥 Download PDF Report",
                data=create_pdf(
                    soil_result,
                    "Soil Health Report"
                ),
                file_name="soil_health_report.pdf",
                mime="application/pdf"
            )

        with col2:

            st.download_button(
                "📊 Download Excel Report",
                data=create_excel(
                    soil_result,
                    "Soil Health"
                ),
                file_name="soil_health_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        st.info(
            "Note: The nutrient status ranges are illustrative only. "
            "Actual soil nutrient ratings depend on laboratory methods, "
            "units, soil type and crop requirements."
        )


# =====================================================
# RECOMMENDATION HISTORY PAGE
# =====================================================

if page == "📜 Recommendation History":

    st.title("📜 Recommendation History")

    st.write(
        "View your previously generated crop recommendations."
    )

    history = database.get_recommendations()

    if history.empty:

        st.info(
            "No recommendations available yet. "
            "Visit Crop Recommendation and generate your first result."
        )

    else:

        st.markdown("### 📊 History Overview")

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Records",
            len(history)
        )

        col2.metric(
            "Different Districts",
            history["district"].nunique()
        )

        st.markdown("---")

        st.markdown("### 📋 Saved Recommendations")

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        pdf_data = create_pdf(
            history,
            "AgriSmart Recommendation History"
        )

        excel_data = create_excel(
            history,
            "History"
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.download_button(
                "📄 Download PDF",
                data=pdf_data,
                file_name="recommendation_history.pdf",
                mime="application/pdf"
            )

        with col2:

            st.download_button(
                "📊 Download Excel",
                data=excel_data,
                file_name="recommendation_history.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        with col3:

            st.download_button(
                "📥 Download CSV",
                data=history.to_csv(index=False),
                file_name="recommendation_history.csv",
                mime="text/csv"
            )

        st.markdown("---")

        if st.button(
            "🗑️ Clear All History",
            type="secondary"
        ):

            st.session_state.confirm_delete_history = True

        if st.session_state.get("confirm_delete_history", False):

            st.warning(
                "Are you sure you want to delete all recommendation history?"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button("Yes, Delete All"):

                    database.delete_all_recommendations()

                    st.session_state.confirm_delete_history = False

                    st.success("History deleted.")

                    st.rerun()

            with col2:

                if st.button("Cancel"):

                    st.session_state.confirm_delete_history = False

                    st.rerun()


# =====================================================
# ABOUT PROJECT PAGE
# =====================================================

if page == "ℹ️ About Project":

    st.title("ℹ️ About AgriSmart")

    st.markdown(
        """
        <div class="section-card">
            <h2>🌱 Smart Crop Recommendation System</h2>
            <p>
                AgriSmart is a smart agriculture platform designed
                to help users explore crop recommendations using
                machine learning and environmental information.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### 🎯 Project Objectives")

    st.write(
        "- Provide machine-learning-based crop suggestions."
    )

    st.write(
        "- Display weather information for Karnataka districts."
    )

    st.write(
        "- Provide basic soil health analysis."
    )

    st.write(
        "- Maintain recommendation history."
    )

    st.write(
        "- Generate downloadable reports."
    )

    st.markdown("---")

    st.markdown("### ⚙️ Technologies Used")

    technologies = pd.DataFrame({

        "Technology": [
            "Python",
            "Streamlit",
            "Machine Learning",
            "Random Forest",
            "Pandas",
            "SQLite",
            "Open-Meteo API"
        ],

        "Purpose": [
            "Programming language",
            "Web application",
            "Crop prediction",
            "Classification model",
            "Data processing",
            "Recommendation history",
            "Weather information"
        ]

    })

    st.dataframe(
        technologies,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.markdown("### 🌾 Current Model Information")

    st.info(
        "The current trained model supports five crops: "
        "Rice, Maize, Coconut, Coffee and Cotton. "
        "The model uses Nitrogen, Phosphorus, Potassium, "
        "temperature, humidity, pH and rainfall as input features. "
        "Its predictions require further validation using "
        "representative Karnataka agricultural data."
    )

    st.markdown("---")

    st.caption(
        "AgriSmart | Smart Agriculture Platform | Karnataka"
    )


# =====================================================
# FOOTER
# =====================================================

st.markdown(
    """
    <div class="footer">
        🌱 AgriSmart | Smart Agriculture Platform
        <br>
        Empowering Agriculture with Machine Learning
    </div>
    """,
    unsafe_allow_html=True
)
