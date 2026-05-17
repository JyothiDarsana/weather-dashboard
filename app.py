import streamlit as st
import requests
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime

st.set_page_config(
    page_title="Multi-City Weather Dashboard",
    page_icon="🌦️",
    layout="wide"
)

st.markdown("""
<style>
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
[data-testid="stMain"],
[data-testid="block-container"] {
    background: #FFFFFF !important;
}

[data-testid="stSidebarContent"] {
    background:#FFFFFF;
    border-right:1.5px solid #E0E7EF;
    padding-top:0 !important;
}
[data-testid="stSidebarContent"] * { color:#1A2A4A; }

/* Blue border on text inputs — clearly visible */
[data-testid="stSidebarContent"] input[type="text"] {
    border:2.5px solid #1565C0 !important;
    border-radius:10px !important;
    padding:0.5rem 0.75rem !important;
    font-size:0.9rem !important;
    color:#1A2A4A !important;
    background:#EBF3FF !important;
    box-shadow: 0 0 0 4px rgba(21,101,192,0.10) !important;
    transition: box-shadow .2s, border-color .2s !important;
}
[data-testid="stSidebarContent"] input[type="text"]:focus {
    border-color:#0D47A1 !important;
    box-shadow: 0 0 0 5px rgba(21,101,192,0.22) !important;
    outline: none !important;
}
[data-testid="stSidebarContent"] input[type="text"]::placeholder {
    color:#7AA7D9 !important;
    font-style:italic !important;
}

/* Selectbox blue border */
[data-testid="stSidebarContent"] [data-baseweb="select"] > div {
    border:2.5px solid #1565C0 !important;
    border-radius:10px !important;
    background:#EBF3FF !important;
}

[data-testid="stSidebarContent"] .stButton > button {
    background:#1565C0 !important;
    color:#FFFFFF !important;
    border:none !important;
    border-radius:50px !important;
    padding:0.5rem 1.2rem !important;
    font-weight:700 !important;
    font-size:0.9rem !important;
    width:100% !important;
    letter-spacing:.01em !important;
    transition: background .18s, box-shadow .18s !important;
    box-shadow: 0 2px 8px rgba(21,101,192,0.22) !important;
}
[data-testid="stSidebarContent"] .stButton > button:hover {
    background:#0D47A1 !important;
    color:#FFFFFF !important;
    box-shadow: 0 4px 14px rgba(21,101,192,0.32) !important;
}
[data-testid="stSidebarContent"] .stButton > button * {
    color:#FFFFFF !important;
}
/* Primary button (Get Weather) white text */
.stButton > button[kind="primary"],
.stButton > button[kind="primary"] * {
    color:#FFFFFF !important;
}

[data-testid="stMetric"] {
    background:#FFFFFF;
    border:1.5px solid #E0E7EF;
    border-radius:16px;
    padding:1.1rem 1.2rem;
}
[data-testid="stMetricLabel"] p { color:#607D8B !important; font-size:1rem !important; font-weight:600 !important; }
[data-testid="stMetricValue"]   {
    color:#1A2A4A !important;
    font-size:1.9rem !important;
    font-weight:700 !important;
}

[data-baseweb="tab-list"] { gap:6px; background:transparent; }
[data-baseweb="tab"] {
    background:#FFFFFF; border:1.5px solid #E0E7EF;
    border-radius:50px; padding:5px 20px;
    color:#1A2A4A; font-size:.84rem; font-weight:500;
}
[aria-selected="true"][data-baseweb="tab"] {
    background:#1565C0 !important;
    color:#FFFFFF !important;
    border-color:#1565C0 !important;
}

h1 { color:#1A2A4A !important; font-weight:800 !important; }
h2 { color:#1A2A4A !important; font-weight:700 !important; }
h3 { color:#1A2A4A !important; font-weight:600 !important; }

.stButton > button[kind="primary"] {
    background:#1565C0; color:white; border:none;
    border-radius:50px; font-weight:600;
    padding:0.55rem 1.6rem; width:100%;
}
.stButton > button[kind="primary"]:hover { background:#0D47A1; }
hr { border-color:#E0E7EF; }
</style>
""", unsafe_allow_html=True)



# BADGE HELPER

def badge(text, bg="#E3F2FD", fg="#1565C0"):
    return (f'<span style="background:{bg};color:{fg};border-radius:50px;'
            f'padding:3px 12px;font-size:.78rem;font-weight:600">{text}</span>')

# WMO WEATHER CODES

WMO_DESC = {
    0:"Clear sky",1:"Mainly clear",2:"Partly cloudy",3:"Overcast",
    45:"Foggy",48:"Icy fog",51:"Light drizzle",53:"Moderate drizzle",
    55:"Dense drizzle",61:"Slight rain",63:"Moderate rain",65:"Heavy rain",
    71:"Slight snow",73:"Moderate snow",75:"Heavy snow",80:"Slight showers",
    81:"Moderate showers",82:"Violent showers",95:"Thunderstorm",
    96:"Thunderstorm + hail",99:"Heavy thunderstorm",
}
WMO_ICON = {
    0:"☀️",1:"🌤️",2:"⛅",3:"☁️",45:"🌫️",48:"🌫️",
    51:"🌦️",53:"🌦️",55:"🌦️",61:"🌧️",63:"🌧️",65:"🌧️",
    71:"🌨️",73:"🌨️",75:"🌨️",80:"🌦️",81:"🌧️",82:"⛈️",
    95:"⛈️",96:"⛈️",99:"⛈️",
}
def wx_desc(code): return WMO_DESC.get(code, f"Code {code}")
def wx_icon(code): return WMO_ICON.get(code, "🌡️")



# API 1 — GEOCODING

def search_city_candidates(city_name, count=10):
    url    = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city_name, "count": count, "language": "en", "format": "json"}
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        if "results" not in data or not data["results"]:
            return []
        out = []
        for item in data["results"]:
            admin = item.get("admin1", "")
            parts = [item["name"]]
            if admin: parts.append(admin)
            parts.append(item.get("country", ""))
            out.append({
                "label":        ", ".join(filter(None, parts)),
                "city":         item["name"],
                "country":      item.get("country", "Unknown"),
                "country_code": item.get("country_code", ""),
                "admin1":       admin,
                "latitude":     item["latitude"],
                "longitude":    item["longitude"],
                "timezone":     item.get("timezone", "auto"),
                "population":   item.get("population", 0),
            })
        return out
    except Exception as e:
        st.error(f"Geocoding error: {e}")
        return []



# API 2 — OPEN-METEO WEATHER

def get_weather_data(lat, lon, tz="auto"):
    url    = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude":  lat,
        "longitude": lon,
        "current": [
            "temperature_2m", "wind_speed_10m",
            "relative_humidity_2m", "apparent_temperature",
            "precipitation", "weather_code",
        ],
        "daily": [
            "temperature_2m_max", "temperature_2m_min",
            "precipitation_sum", "wind_speed_10m_max",
            "precipitation_probability_max",
        ],
        "timezone": tz,
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Weather API error: {e}")
        return None


# API 3 — REST COUNTRIES

def get_country_info(country_name):
    try:
        r = requests.get(
            f"https://restcountries.com/v3.1/name/{country_name}",
            timeout=10
        )
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list) and data:
            c          = data[0]
            currencies = c.get("currencies", {})
            cur_str    = "N/A"
            if currencies:
                k       = list(currencies.keys())[0]
                cur     = currencies[k]
                cur_str = f"{cur.get('name', k)} ({cur.get('symbol', k)})"
            capital = c.get("capital", ["N/A"])
            return {
                "flag_png":     c["flags"].get("png", ""),
                "currency":     cur_str,
                "timezones":    c.get("timezones", ["N/A"]),
                "capital":      capital[0] if capital else "N/A",
                "official_name":c.get("name", {}).get("official", country_name),
                "region":       c.get("region", "N/A"),
                "subregion":    c.get("subregion", "N/A"),
                "population":   c.get("population", 0),
            }
    except Exception:
        pass
    return None



# 7-DAY FORECAST CHART

def plot_forecast(weather_data, city_name):
    daily = weather_data.get("daily", {})
    if not daily:
        st.warning("No forecast data available.")
        return

    dates_raw = daily.get("time", [])
    max_temp  = daily.get("temperature_2m_max", [])
    min_temp  = daily.get("temperature_2m_min", [])
    precip    = daily.get("precipitation_sum", [])
    dates     = [datetime.strptime(d, "%Y-%m-%d").strftime("%a\n%b %d")
                 for d in dates_raw]

    fig, ax1 = plt.subplots(figsize=(9, 3.8))
    fig.patch.set_facecolor("#FFFFFF")
    ax1.set_facecolor("#FFFFFF")

    ax1.plot(dates, max_temp, marker='o', color="#1565C0",
             linewidth=2.5, markersize=7, label="Max °C", zorder=3)
    ax1.plot(dates, min_temp, marker='o', color="#90CAF9",
             linewidth=2.5, markersize=7, label="Min °C", zorder=3)
    ax1.fill_between(dates, min_temp, max_temp, color="#2196F3", alpha=0.10)

    ax1.set_ylabel("Temperature (°C)", color="#1A2A4A", fontsize=10)
    ax1.tick_params(axis='y', colors='#607D8B', labelsize=9)
    ax1.tick_params(axis='x', colors='#1A2A4A', labelsize=8.5)
    for sp in ax1.spines.values():
        sp.set_edgecolor("#E0E7EF")
    ax1.set_title(f"7-Day Forecast — {city_name}",
                  color="#1A2A4A", fontsize=12, fontweight='bold', pad=10)

    if precip:
        ax2 = ax1.twinx()
        ax2.set_facecolor("#FFFFFF")
        ax2.bar(dates, precip, color="#2196F3", alpha=0.25,
                label="Precip mm", zorder=2, width=0.4)
        ax2.set_ylabel("Precipitation (mm)", color="#2196F3", fontsize=9)
        ax2.tick_params(axis='y', colors='#2196F3', labelsize=8)
        for sp in ax2.spines.values():
            sp.set_edgecolor("#E0E7EF")

    p1 = mpatches.Patch(color="#1565C0",            label="Max °C")
    p2 = mpatches.Patch(color="#90CAF9",            label="Min °C")
    p3 = mpatches.Patch(color="#2196F3", alpha=0.4, label="Precip mm")
    ax1.legend(handles=[p1, p2, p3], loc="upper right",
               facecolor="#FFFFFF", edgecolor="#E0E7EF",
               labelcolor="#1A2A4A", fontsize=8.5, framealpha=1)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


if "selected_cities" not in st.session_state:
    st.session_state.selected_cities = []

MAX_CITIES = 5


# SIDEBAR
with st.sidebar:
    # Styled sidebar header banner
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, #1565C0 0%, #1976D2 100%);
        margin: -1rem -1rem 1.2rem -1rem;
        padding: 1.4rem 1.2rem 1.2rem;
        border-bottom: 2px solid #0D47A1;
    ">
      <p style="margin:0 0 .15rem;font-size:.68rem;font-weight:700;
                letter-spacing:.12em;color:rgba(255,255,255,.65);
                text-transform:uppercase">Real-Time Intelligence</p>
      <p style="margin:0;font-size:1.05rem;font-weight:800;
                color:#FFFFFF;letter-spacing:-.01em">🌦️ City Manager</p>
    </div>
    <p style="margin:0 0 .5rem;font-size:.72rem;font-weight:700;
              letter-spacing:.1em;color:#1565C0;
              text-transform:uppercase">Search &amp; Add Cities</p>
    """, unsafe_allow_html=True)

    city_input = st.text_input(
        "City name",
        placeholder="e.g. Kochi, Berlin, Lyon…",
        label_visibility="collapsed",
        key="city_search_input"
    )

    candidates = []
    if city_input and len(city_input) >= 2:
        with st.spinner("Searching…"):
            candidates = search_city_candidates(city_input, count=10)

    chosen_candidate = None

    if candidates:
        countries   = sorted(set(c["country"] for c in candidates))
        sel_country = st.selectbox(
            "Filter by country",
            ["All countries"] + countries,
            key="country_filter"
        )
        filtered = (candidates if sel_country == "All countries"
                    else [c for c in candidates if c["country"] == sel_country])

        if filtered:
            labels    = [c["label"] for c in filtered]
            sel_label = st.selectbox("Select city", labels, key="city_select")
            chosen_candidate = next(
                c for c in filtered if c["label"] == sel_label
            )
            st.caption(
                f"{chosen_candidate['latitude']:.4f}°, "
                f"{chosen_candidate['longitude']:.4f}°  ·  "
                f"{chosen_candidate['timezone']}"
            )

            already  = any(c["label"] == chosen_candidate["label"]
                           for c in st.session_state.selected_cities)
            at_limit = len(st.session_state.selected_cities) >= MAX_CITIES

            if already:
                st.info("  Already added")
            elif at_limit:
                st.warning(f"Max {MAX_CITIES} cities reached")
            else:
                if st.button("＋  Add City", use_container_width=True):
                    st.session_state.selected_cities.append(chosen_candidate)
                    st.rerun()
        else:
            st.warning("No cities found for that country.")

    elif city_input and len(city_input) >= 2:
        st.warning("No results found. Try a different spelling.")

    n = len(st.session_state.selected_cities)
    sel_header = (
        "<div style='margin:1rem 0 .6rem;padding:.65rem .9rem;"
        "background:#F0F6FF;border-radius:10px;"
        "border-left:3px solid #1565C0;"
        "display:flex;align-items:center;justify-content:space-between'>"
        "<span style='font-size:.72rem;font-weight:700;letter-spacing:.1em;"
        "color:#1565C0;text-transform:uppercase'>Selected Cities</span>"
        f"<span style='background:#1565C0;color:#fff;font-size:.72rem;"
        f"font-weight:700;border-radius:50px;padding:2px 10px'>{n} / {MAX_CITIES}</span>"
        "</div>"
    )
    st.markdown(sel_header, unsafe_allow_html=True)

    if not st.session_state.selected_cities:
        st.markdown(
            "<p style='color:#90A4AE;font-size:.82rem;"
            "text-align:center;padding:.5rem 0'>No cities added yet</p>",
            unsafe_allow_html=True
        )
    else:
        for i, city in enumerate(st.session_state.selected_cities):
            c1, c2 = st.columns([4, 1])
            c1.markdown(
                f"<div style='padding:.3rem 0'>"
                f"<span style='font-weight:700;font-size:.88rem;color:#1A2A4A'>"
                f"{city['city']}</span><br>"
                f"<span style='font-size:.75rem;color:#607D8B'>"
                f"{city['country']}</span></div>",
                unsafe_allow_html=True
            )
            if c2.button("✕", key=f"rm_{i}", help=f"Remove {city['city']}"):
                st.session_state.selected_cities.pop(i)
                st.rerun()

    st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
    if st.session_state.selected_cities:
        # CHANGE 1: Removed 🌤️ emoji from Get Weather button
        fetch_btn = st.button(
            "Get Weather", type="primary", use_container_width=True
        )
    else:
        fetch_btn = False
        # CHANGE 1: Removed 🌤️ emoji from disabled Get Weather button
        st.button("Get Weather", disabled=True, use_container_width=True)



# MAIN PAGE

st.markdown("""
<div style="width:100%;text-align:center;padding:3rem 1rem 2.2rem;display:block">
  <div style="margin:0 auto 1rem auto;display:flex;align-items:center;justify-content:center">
    <div style="
        width:64px;height:64px;border-radius:18px;
        background:linear-gradient(135deg,#1565C0 0%,#1976D2 100%);
        display:flex;align-items:center;justify-content:center;
        box-shadow:0 4px 18px rgba(21,101,192,0.28);
    ">
      <svg width="36" height="36" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="4" fill="white"/>
        <path d="M12 2v2M12 20v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M2 12h2M20 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"
              stroke="white" stroke-width="2" stroke-linecap="round"/>
        <path d="M6 14a4 4 0 0 1 4-4h1a3 3 0 0 1 3 3v0a3 3 0 0 1-3 3H7a1 1 0 0 1-1-1v-1z"
              fill="rgba(255,255,255,0.5)"/>
      </svg>
    </div>
  </div>
  <h1 style="
      margin:0 0 .6rem;
      font-size:2.8rem;
      font-weight:900;
      color:#1A2A4A;
      letter-spacing:-.04em;
      line-height:1.1;
      text-align:center;
  ">Multi-City Weather Dashboard</h1>
  <p style="
      color:#607D8B;font-size:1.05rem;
      font-weight:400;margin:0 auto;
      max-width:520px;line-height:1.6;
      text-align:center;
  ">
    Monitor live weather across up to <strong style="color:#1565C0">5 cities</strong>
    simultaneously — real-time data, 7-day forecasts &amp; country insights.
  </p>
</div>
""", unsafe_allow_html=True)


if not st.session_state.selected_cities:
    col1, col2, col3 = st.columns(3, gap="medium")
    cards = [
        ("🔍", "Search Any City",
         "Type any city name in the sidebar. No hardcoded list — every city on Earth is geocoded live via API."),
        ("🌐", "Country Disambiguation",
         
         "Filter results by country to always pick the right city."),
        ("📊", "Up to 5 Cities",
         "Each city gets its own full tab — temperature, feels-like, wind, humidity, 7-day forecast chart & country info."),
    ]
    for col, (icon, title, desc) in zip([col1, col2, col3], cards):
        col.markdown(f"""
        <div style="
            background:#FFFFFF;
            border:1.5px solid #E0E7EF;
            border-radius:20px;
            padding:2rem 1.6rem;
            text-align:center;
            height:100%;
            transition:box-shadow .2s;
        ">
          <div style="
              width:56px;height:56px;border-radius:14px;
              margin:0 auto 1rem;
              background:linear-gradient(135deg,#E3F2FD 0%,#BBDEFB 100%);
              display:flex;align-items:center;
              justify-content:center;font-size:1.6rem;
          ">{icon}</div>
          <p style="
              font-weight:800;color:#1A2A4A;
              margin:0 0 .55rem;font-size:1.05rem;
              letter-spacing:-.01em;
          ">{title}</p>
          <p style="
              color:#607D8B;font-size:.9rem;
              margin:0;line-height:1.65;
          ">{desc}</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("""
    <p style="
        text-align:center;
        color:#607D8B;
        font-size:.93rem;
        font-weight:500;
        margin:0.6rem 0 0;
        letter-spacing:.01em;
    ">
        Search and add cities in the sidebar, then click
        <span style="color:#1565C0;font-weight:700">Get Weather</span>
        to launch the dashboard
    </p>""", unsafe_allow_html=True)


elif not fetch_btn:
    st.markdown(f"""
    <div style="background:#E3F2FD;border:1.5px solid #90CAF9;border-radius:14px;
                padding:1rem 1.4rem">
      <span style="color:#1565C0;font-weight:600;font-size:.93rem">
        {n} {"city" if n == 1 else "cities"} ready —
        click <b>Get Weather</b> in the sidebar to load the dashboard.
      </span>
    </div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    for city in st.session_state.selected_cities:
        st.markdown(
            f"&nbsp;&nbsp;**{city['city']}**, {city['country']} "
            f"<span style='color:#607D8B;font-size:.82rem'>"
            f"({city['latitude']:.2f}°, {city['longitude']:.2f}°)</span>",
            unsafe_allow_html=True
        )


else:
    cities = st.session_state.selected_cities

    
    weather_cache = {}
    with st.spinner("Fetching live weather for all cities…"):
        for meta in cities:
            weather_cache[meta["label"]] = get_weather_data(
                meta["latitude"], meta["longitude"], meta["timezone"]
            )

    # Section label
    st.markdown(
        f'<p style="color:#607D8B;font-size:.82rem;font-weight:600;'
        f'letter-spacing:.06em;text-transform:uppercase;margin-bottom:.6rem">'
        f'Showing {n} {"city" if n==1 else "cities"} — select a tab below</p>',
        unsafe_allow_html=True
    )

    # One tab per city
    tabs = st.tabs([f"{c['city']}, {c['country']}" for c in cities])

    for tab, meta in zip(tabs, cities):
        with tab:
            weather = weather_cache.get(meta["label"])
            if not weather:
                st.error(f"Could not load weather for {meta['city']}.")
                continue

            cur  = weather.get("current", {})
            code = cur.get("weather_code", 0)

           
            st.markdown(f"""
            <div style="background:#FFFFFF;border:1.5px solid #E0E7EF;
                        border-radius:18px;padding:1.4rem 1.8rem;margin-bottom:1rem">
              <div style="display:flex;align-items:flex-start;
                          justify-content:space-between;flex-wrap:wrap;gap:10px">
                <div>
                  <p style="margin:0;font-size:1.85rem;font-weight:800;
                             color:#1A2A4A;letter-spacing:-.02em">
                    {wx_icon(code)}&nbsp;{meta['city']}
                  </p>
                  <p style="margin:.25rem 0 0;color:#607D8B;font-size:.84rem">
                    {meta['country']}
                    &nbsp;·&nbsp; {meta['latitude']:.4f}°N,
                    {meta['longitude']:.4f}°E
                    &nbsp;·&nbsp; {meta['timezone']}
                  </p>
                </div>
                <div style="background:#E3F2FD;border-radius:50px;
                            padding:.35rem 1.1rem;align-self:center">
                  <span style="color:#1565C0;font-weight:600;font-size:.83rem">
                    {wx_desc(code)}
                  </span>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            # 5 metric cards
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Temperature",    f"{cur.get('temperature_2m','–')} °C")
            m2.metric("Apparent Temp",  f"{cur.get('apparent_temperature','–')} °C")
            m3.metric("Wind Speed",     f"{cur.get('wind_speed_10m','–')} km/h")
            m4.metric("Humidity",       f"{cur.get('relative_humidity_2m','–')} %")
            daily        = weather.get("daily", {})
            today_precip = (daily.get("precipitation_sum") or [0])[0]
            today_prob   = (daily.get("precipitation_probability_max") or [None])[0]
            precip_val   = f"{today_precip} mm"
            m5.metric("Precipitation",  f"{today_precip} mm")

            st.markdown('<hr style="margin:1rem 0">', unsafe_allow_html=True)

            # Country info + 7-day chart
            left, right = st.columns([1, 2], gap="large")

            with left:
                info = get_country_info(meta["country"])
                st.markdown("### Country Info")
                if info:
                    if info["flag_png"]:
                        st.image(info["flag_png"], width=108)
                    rows = [
                        ("Official name", info["official_name"]),
                        ("Capital",       info["capital"]),
                        ("Currency",      info["currency"]),
                        ("Region",        f"{info['subregion']}, {info['region']}"),
                        ("Population",    f"{info['population']:,}"),
                        ("Timezone",      info["timezones"][0]),
                    ]
                    trs = "".join(
                        f'<tr>'
                        f'<td style="padding:7px 10px 7px 0;color:#607D8B;'
                        f'font-size:.95rem;white-space:nowrap;font-weight:500">{k}</td>'
                        f'<td style="padding:7px 0 7px 10px;color:#1A2A4A;'
                        f'font-size:.95rem;font-weight:600">{v}</td>'
                        f'</tr>'
                        for k, v in rows
                    )
                    st.markdown(f"""
                    <div style="background:#FFFFFF;border:1.5px solid #E0E7EF;
                                border-radius:14px;padding:.9rem 1.1rem;
                                margin-top:.7rem">
                      <table style="width:100%;border-collapse:collapse">
                        {trs}
                      </table>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.warning("Country data unavailable.")
                    st.caption(f"{meta['timezone']}")

            with right:
                st.markdown("### 7-Day Forecast")
                plot_forecast(weather, meta["city"])