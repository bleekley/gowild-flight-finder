# ✈️ GoWild Flight Finder

A Streamlit application to help Frontier Airlines GoWild All-You-Can-Fly Pass holders discover direct flights from Denver (DEN) and time their bookings perfectly.

![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?logo=streamlit)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)

## 🎯 Features

### 🔍 Flight Search
- Browse all Frontier flights departing from Denver (DEN)
- Filter by date, destination, and time of day
- Real-time booking window countdown timers
- Estimated taxes & fees for each flight

### 📅 Blackout Calendar
- Visual calendar highlighting all 2025 blackout dates
- Check any date for GoWild availability
- Export blackout dates for your calendar

### 🗺️ Route Browser
- Explore 35+ direct destinations from Denver
- View flight frequencies and typical durations
- Domestic and international route information

### 💰 Cost Calculator
- Itemized breakdown of taxes and fees
- Optional add-ons (carry-on, seat selection)
- Domestic: ~$15-25 | International: ~$65-120

### 📖 GoWild Guide
- Comprehensive booking rules explanation
- Pro tips and strategies for success
- FAQ and pass type comparisons

## 🚀 Quick Start

### Local Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/gowild-flight-finder.git
cd gowild-flight-finder

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

### API Configuration (Optional)

For live flight data, create `.streamlit/secrets.toml`:

```toml
RAPIDAPI_KEY = "your-aerodatabox-api-key"
```

Get your API key from [RapidAPI - AeroDataBox](https://rapidapi.com/aedbx-aedbx/api/aerodatabox)

Without an API key, the app uses simulated flight schedules based on typical Frontier operations.

## 📁 Project Structure

```
├── app.py                    # Main application entry point
├── requirements.txt          # Python dependencies
├── .streamlit/
│   ├── config.toml          # Streamlit theme configuration
│   └── secrets.toml.example # API key template
├── pages/
│   ├── 1_Search.py          # Flight search interface
│   ├── 2_Routes.py          # Route browser
│   ├── 3_Calendar.py        # Blackout calendar
│   └── 4_Guide.py           # GoWild guide
└── utils/
    ├── api.py               # Flight data API integration
    ├── data.py              # Static route data
    └── gowild.py            # Booking rules & cost calculator
```

## 📋 GoWild Booking Rules

| Flight Type | Booking Window Opens |
|-------------|---------------------|
| **Domestic** | 12:01 AM MT, 1 day before departure |
| **International** | 12:01 AM MT, 10 days before departure |

### 2025 Blackout Dates
- Jan 2-5, Feb 14-17, Mar 7-16, Apr 17-21
- May 23-26, Jul 3-7, Aug 29-Sep 1
- Nov 25-26, Nov 29-30, Dec 20-23, Dec 26-31

## ⚠️ Disclaimer

This app shows **schedule information only**. GoWild seat availability is capacity-controlled and cannot be verified via any API. Always check actual availability on [flyfrontier.com](https://www.flyfrontier.com).

This is an unofficial tool and is not affiliated with Frontier Airlines.

## 🛠️ Tech Stack

- **Frontend**: Streamlit 1.30+
- **Language**: Python 3.10+
- **APIs**: AeroDataBox (via RapidAPI)
- **Timezone**: zoneinfo (Python stdlib)

## 📄 License

MIT License - feel free to use and modify for your own purposes.

---

**Built for GoWild pass holders who want to maximize their travel! ✈️🌎**
