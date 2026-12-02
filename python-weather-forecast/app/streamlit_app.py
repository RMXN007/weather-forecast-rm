"""Editorial-style Streamlit Weather Forecast Dashboard connected to FastAPI."""

import os
from typing import Any, Dict, Optional

import plotly.graph_objects as go
import requests
import streamlit as st

API_BASE_URL = os.getenv("WEATHER_API_URL", "http://127.0.0.1:8000").rstrip("/")

PALETTE = {
    "ivory": "#F6F4EE",
    "ivory_card": "#FDFCF9",
    "teal": "#245B57",
    "sage": "#A8B8A0",
    "terracotta": "#C47B5A",
    "charcoal": "#303A38",
    "muted_text": "#5E6966",
    "border": "#DDD8CA",
}


def apply_editorial_theme() -> None:
    """Apply the warm ivory, deep teal, muted sage, terracotta, and charcoal theme."""
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {PALETTE["ivory"]};
            color: {PALETTE["charcoal"]};
            font-family: "Georgia", "Times New Roman", serif;
        }}
        .block-container {{
            max-width: 980px;
            padding-top: 2.2rem;
            padding-bottom: 3rem;
        }}
        h1, h2, h3, h4 {{
            color: {PALETTE["teal"]};
            font-family: "Georgia", "Times New Roman", serif;
            letter-spacing: -0.01em;
        }}
        p, li, label, .stMarkdown, .stTextInput label, .stSelectbox label {{
            color: {PALETTE["charcoal"]};
            font-family: "Inter", "Segoe UI", sans-serif;
        }}
        .editorial-header {{
            border-bottom: 1px solid {PALETTE["border"]};
            padding-bottom: 1rem;
            margin-bottom: 1.5rem;
        }}
        .editorial-kicker {{
            font-family: "Inter", "Segoe UI", sans-serif;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: {PALETTE["terracotta"]};
            font-weight: 600;
            margin-bottom: 0.25rem;
        }}
        .editorial-card {{
            background-color: {PALETTE["ivory_card"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 8px;
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
        }}
        .metric-label {{
            font-family: "Inter", "Segoe UI", sans-serif;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {PALETTE["muted_text"]};
        }}
        .metric-value {{
            font-family: "Georgia", "Times New Roman", serif;
            font-size: 1.55rem;
            color: {PALETTE["teal"]};
            font-weight: 600;
        }}
        .stButton > button {{
            background-color: {PALETTE["teal"]};
            color: #FFFFFF;
            border: 1px solid {PALETTE["teal"]};
            border-radius: 6px;
            font-family: "Inter", "Segoe UI", sans-serif;
            font-weight: 500;
            padding: 0.45rem 1.2rem;
        }}
        .stButton > button:hover {{
            background-color: #1C4845;
            border-color: #1C4845;
            color: #FFFFFF;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def fetch_forecast(city: str, forecast_days: int) -> Dict[str, Any]:
    """Call the FastAPI /forecast endpoint and return the parsed JSON response."""
    response = requests.post(
        f"{API_BASE_URL}/forecast",
        json={"city": city, "forecast_days": forecast_days},
        timeout=25,
    )
    if response.status_code == 200:
        return response.json()

    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text or f"HTTP {response.status_code}"
    raise RuntimeError(f"{response.status_code}: {detail}")


def render_temperature_chart(daily: list) -> go.Figure:
    """Create a clean editorial temperature range and rain probability chart."""
    dates = [item["date"] for item in daily]
    temp_max = [item["temp_max_c"] for item in daily]
    temp_min = [item["temp_min_c"] for item in daily]
    rain_prob = [item["precipitation_probability_pct"] for item in daily]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=temp_max,
            name="Max Temp (°C)",
            mode="lines+markers",
            line=dict(color=PALETTE["terracotta"], width=2.5),
            marker=dict(size=7, color=PALETTE["terracotta"]),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=temp_min,
            name="Min Temp (°C)",
            mode="lines+markers",
            line=dict(color=PALETTE["teal"], width=2.5),
            marker=dict(size=7, color=PALETTE["teal"]),
        )
    )
    fig.add_trace(
        go.Bar(
            x=dates,
            y=rain_prob,
            name="Rain Probability (%)",
            yaxis="y2",
            marker_color=PALETTE["sage"],
            opacity=0.45,
        )
    )

    fig.update_layout(
        paper_bgcolor=PALETTE["ivory_card"],
        plot_bgcolor=PALETTE["ivory_card"],
        font=dict(color=PALETTE["charcoal"], family="Inter, Segoe UI, sans-serif", size=12),
        margin=dict(l=20, r=20, t=30, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        xaxis=dict(showgrid=False, linecolor=PALETTE["border"]),
        yaxis=dict(
            title="Temperature (°C)",
            gridcolor="#EAE6DA",
            zeroline=False,
        ),
        yaxis2=dict(
            title="Rain Prob (%)",
            overlaying="y",
            side="right",
            range=[0, 100],
            showgrid=False,
        ),
        height=340,
    )
    return fig


def main() -> None:
    st.set_page_config(
        page_title="Weather Forecast",
        page_icon="🌤️",
        layout="centered",
    )
    apply_editorial_theme()

    st.markdown(
        """
        <div class="editorial-header">
            <div class="editorial-kicker">Open-Meteo Live Weather</div>
            <h1 style="margin:0;">Weather Forecast</h1>
            <p style="margin-top:0.35rem; color:#5E6966;">
                Current conditions and 7-day outlook for any city, served via FastAPI.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("city_search_form", clear_on_submit=False):
        col1, col2, col3 = st.columns([3, 1.3, 1.1])
        with col1:
            city_input = st.text_input(
                "City name",
                placeholder="e.g., Pune, London, Tokyo",
                label_visibility="collapsed",
            )
        with col2:
            forecast_days = st.selectbox(
                "Forecast days",
                options=[3, 5, 7],
                index=2,
                format_func=lambda d: f"{d}-day outlook",
                label_visibility="collapsed",
            )
        with col3:
            submitted = st.form_submit_button("Get Forecast", use_container_width=True)

    if submitted:
        cleaned_city = city_input.strip()
        if not cleaned_city:
            st.warning("Please enter a city name before searching.")
            return

        with st.spinner(f"Fetching weather for {cleaned_city}..."):
            try:
                data = fetch_forecast(cleaned_city, forecast_days)
                st.session_state["last_forecast"] = data
            except requests.exceptions.ConnectionError:
                st.error(
                    f"Could not connect to the FastAPI backend at `{API_BASE_URL}`. "
                    "Make sure the API server is running."
                )
                return
            except requests.exceptions.Timeout:
                st.error("The request to the weather API timed out. Please try again.")
                return
            except RuntimeError as err:
                st.error(f"Weather lookup failed ({err}).")
                return

    data: Optional[Dict[str, Any]] = st.session_state.get("last_forecast")
    if data:
        loc = data["location"]
        cur = data["current"]
        daily = data["daily"]

        st.markdown(
            f"""
            <div class="editorial-card">
                <div class="editorial-kicker">{loc['country']} · {loc['latitude']:.2f}°, {loc['longitude']:.2f}°</div>
                <h2 style="margin-top:0; margin-bottom:0.25rem;">{cur['icon']} {loc['name']}</h2>
                <p style="color:#5E6966; margin-bottom:0.8rem;">
                    {cur['condition']} · Updated {cur['updated_at']} ({data['timezone']})
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Temperature", f"{cur['temperature_c']:.1f} °C")
        m2.metric("Feels Like", f"{cur['feels_like_c']:.1f} °C")
        m3.metric("Humidity", f"{cur['humidity_pct']}%")
        m4.metric("Wind Speed", f"{cur['wind_speed_kmh']:.1f} km/h")

        st.subheader("Daily Outlook")
        st.plotly_chart(render_temperature_chart(daily), use_container_width=True)

        for day in daily:
            c1, c2, c3, c4 = st.columns([1.4, 2.2, 1.4, 1.2])
            c1.write(f"**{day['date']}**")
            c2.write(f"{day['icon']} {day['condition']}")
            c3.write(f"{day['temp_min_c']:.1f}° – {day['temp_max_c']:.1f}°C")
            c4.write(f"💧 {day['precipitation_probability_pct']}%")

    with st.expander("About this forecast & limitations"):
        st.markdown(
            """
            - **How it works:** Your city query is sent from Streamlit to the local **FastAPI** backend,
              which resolves coordinates via the **Open-Meteo Geocoding API** and fetches live conditions
              and daily forecasts from the **Open-Meteo Forecast API**.
            - **Limitations:** Geocoding selects the top matching city for a name, so ambiguous names
              may resolve to the most prominent match. Active internet access is required.
            """
        )


if __name__ == "__main__":
    main()
