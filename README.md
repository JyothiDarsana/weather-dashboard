# Multi-City Weather Dashboard

A real-time weather dashboard built with Streamlit to monitor live weather conditions, 7-day forecasts, and country information for up to 5 cities at once. Search for any city, pick the right one from the dropdown, and hit Get Weather.

---

## APIs Used

- **Open-Meteo Geocoding** — Converts city names into coordinates and timezone info
  https://geocoding-api.open-meteo.com/v1/search

- **Open-Meteo Forecast** — Fetches current weather and 7-day daily forecast data
  https://api.open-meteo.com/v1/forecast

- **REST Countries** — Returns country details like capital, currency, population and flag
  https://restcountries.com/v3.1/name/{country}

All three APIs are free and require no authentication.

---

## Libraries Used

- **streamlit** — builds the entire web UI including sidebar, tabs, metrics and layout
- **requests** — handles all HTTP calls to the external APIs
- **matplotlib** — renders the 7-day temperature and precipitation chart
- **datetime** — formats forecast date strings into readable day labels

To install, run:

    pip install streamlit requests matplotlib

---

## Running the App

Once dependencies are installed, start the app with:

    python -m streamlit run app.py

Then open a browser at http://localhost:8501

---

## Challenges Faced

**City name ambiguity** was the first hurdle — names like "Kochi" exist in both India and Japan. The geocoding API returns all matches, so a country filter was added to allow picking the correct city before adding it.

**API timeouts** on slower networks caused the app to hang. This was handled by setting a 10-second timeout on every API call and wrapping them in try/except blocks so the app shows a clean error message instead of crashing.

**Precipitation data** from the current weather response is an instantaneous reading, which is almost always 0.0 even during active rain. To show something meaningful, the app pulls today's accumulated total from the daily forecast instead, giving a much more useful figure.
