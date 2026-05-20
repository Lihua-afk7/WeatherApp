from flask import Flask, render_template, request
import requests
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)

API_KEY = "100b08cee5c359dcc07430432a11c74e"
BASE    = "https://api.openweathermap.org/data/2.5"

def get_weather(city):
    cur = requests.get(f"{BASE}/weather", params={
        "q": city, "appid": API_KEY, "units": "metric"
    })
    if cur.status_code != 200:
        return None, cur.json().get("message", "City not found")

    fcast = requests.get(f"{BASE}/forecast", params={
        "q": city, "appid": API_KEY, "units": "metric"
    })

    current     = cur.json()
    forecast_raw = fcast.json().get("list", [])

    days = defaultdict(list)
    for item in forecast_raw:
        day = datetime.fromtimestamp(item["dt"]).strftime("%A, %d %b")
        days[day].append(item)

    forecast = []
    for day, readings in list(days.items())[:5]:
        best = min(readings, key=lambda r: abs(
            datetime.fromtimestamp(r["dt"]).hour - 12
        ))
        forecast.append({
            "day":      day,
            "temp":     round(best["main"]["temp"]),
            "feels":    round(best["main"]["feels_like"]),
            "humidity": best["main"]["humidity"],
            "wind":     round(best["wind"]["speed"] * 3.6),
            "desc":     best["weather"][0]["description"].capitalize(),
            "icon":     best["weather"][0]["icon"],
        })

    data = {
        "city":     current["name"],
        "country":  current["sys"]["country"],
        "temp":     round(current["main"]["temp"]),
        "feels":    round(current["main"]["feels_like"]),
        "humidity": current["main"]["humidity"],
        "wind":     round(current["wind"]["speed"] * 3.6),
        "desc":     current["weather"][0]["description"].capitalize(),
        "icon":     current["weather"][0]["icon"],
        "uvi":      None,
        "forecast": forecast,
    }

    lat = current["coord"]["lat"]
    lon = current["coord"]["lon"]
    uv  = requests.get(f"{BASE}/uvi", params={
        "lat": lat, "lon": lon, "appid": API_KEY
    })
    if uv.status_code == 200:
        data["uvi"] = uv.json().get("value")

    return data, None


@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    error   = None
    city    = ""

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        if city:
            weather, error = get_weather(city)

    return render_template("index.html", weather=weather, error=error, city=city)


if __name__ == "__main__":
    app.run(debug=True)
