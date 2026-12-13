# Amazon Web Scraper

A full-stack **Amazon India (`amazon.in`) Product Web Scraper** built with **Python, Flask, SQLite3, HTML5, CSS3, and Vanilla JavaScript** as a First-Year B.Tech (Artificial Intelligence & Data Science) semester project.

## Problem Statement
Online shoppers and analysts often struggle to organize product prices, ratings, and availability across multiple Amazon India listings or track how prices change over time.

## Objectives
- Provide a clean, Apple-inspired light-themed interface for discovering and organizing Amazon India products.
- Support **authorized Amazon Product Advertising API (PA-API 5.0)** with a clearly labeled **Local Demonstration Mode** fallback.
- Store products and historical prices in **SQLite3** with full CRUD, search, filtering, sorting, and 2–3 product side-by-side comparison.
- Enable instant **CSV and Excel** exports for both all saved products and filtered results.

## Features
- **Centered Hero & 3D Product Cards:** Haikei-style SVG backgrounds, floating 3D perspective-tilt cards, custom animated cursor (desktop), and Intersection Observer scroll reveals.
- **Dashboard:** Collapsible sidebar, top navigation, summary statistics, search, availability filter, sorting, and one-click exports.
- **Price History:** Automatic price history tracking in SQLite visualized with Chart.js.
- **Product Comparison:** Side-by-side comparison of 2 to 3 products.
- **Authentication:** User signup and login with hashed passwords.

## Technology Stack
- **Backend:** Python 3, Flask, `python-amazon-paapi`, BeautifulSoup4, Requests, Pandas, Openpyxl
- **Database:** SQLite3 (`database/products.db`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Chart.js

## Installation & Execution
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Configure Amazon PA-API 5.0 credentials
# set AMAZON_ACCESS_KEY=your_key
# set AMAZON_SECRET_KEY=your_secret
# set AMAZON_PARTNER_TAG=your_tag

# 3. Run the application
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

## Testing
```bash
python -m pytest -v
```

## Limitations & Future Scope
- Live Amazon data requires valid PA-API 5.0 credentials; without them, the app runs in Local Demonstration Mode.
- Future scope: scheduled price-drop email alerts, browser extension, and multi-region support.

## Developer Details
- **Name:** Vedant Patre
- **Email:** patrevedant88@gmail.com
- **Academic Level:** First-Year B.Tech (Artificial Intelligence & Data Science)
