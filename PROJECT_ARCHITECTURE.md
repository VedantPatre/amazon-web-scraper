# Project Architecture — Amazon Web Scraper

## 1. Overview
- **Project:** Amazon Web Scraper (Amazon India `amazon.in`)
- **Developer:** Vedant Patre (`patrevedant88@gmail.com`)
- **Stack:** Python 3, Flask, SQLite3, BeautifulSoup4, Requests, Pandas, Openpyxl, HTML5, CSS3, Vanilla JavaScript, Chart.js

## 2. Folder Structure
```
amazon-web-scraper/
├── app.py                      # Flask application & routes (auth, pages, APIs, exports)
├── scraper.py                  # Amazon PA-API 5.0 integration + Local Demonstration Mode
├── database.py                 # SQLite3 connection & CRUD helpers
├── requirements.txt            # Python dependencies
├── README.md                   # Complete project documentation
├── GITHUB_RESEARCH.md          # Phase 2 GitHub research
├── PROJECT_ARCHITECTURE.md     # Phase 3 Architecture specification
├── PROJECT_PROGRESS.md         # Phase tracking & status log
├── TASKS.md                    # Granular task checklist
├── database/
│   └── products.db             # SQLite database (users, products, price_history)
├── sample_data/
│   └── sample_products.json    # Local demonstration dataset (Amazon India products)
├── exports/                    # Generated CSV & Excel exports
├── static/
│   ├── css/
│   │   └── style.css           # Design system, layout, 3D cards, responsive rules
│   ├── js/
│   │   └── script.js           # Custom cursor, 3D tilt, Intersection Observer, UI logic
│   └── images/                 # Haikei-style SVG backgrounds & product placeholders
└── templates/
    ├── base.html               # Shared layout, navbar, custom cursor, scripts
    ├── index.html              # Centered hero, floating 3D cards, features, stats
    ├── dashboard.html          # Collapsible sidebar, top nav, stats, search/filter/sort
    ├── product_details.html    # Product info + Price History Chart.js
    ├── comparison.html         # Side-by-side comparison (2 to 3 products)
    ├── saved_products.html     # Saved products management & export
    ├── about.html              # Developer & project details
    ├── login.html              # User login
    └── signup.html             # User registration
```

## 3. Database Schema (`database/products.db`)
1. **`users`**: `id` (PK), `username` (UNIQUE), `email` (UNIQUE), `password_hash`, `created_at`
2. **`products`**: `id` (PK), `product_name`, `product_price` (REAL), `product_rating` (REAL), `review_count` (INTEGER), `availability`, `product_image`, `product_url` (UNIQUE), `source_mode` (`PA-API` | `DEMO`), `date_added`
3. **`price_history`**: `id` (PK), `product_id` (FK -> `products.id` ON DELETE CASCADE), `price` (REAL), `recorded_at`
