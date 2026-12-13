# GitHub Research — Amazon Web Scraper

This document records the public GitHub repositories evaluated and selected as dependencies or architectural references during **Phase 2: GitHub Research**.

## Evaluated Repositories

| Repository | URL | Purpose | License | Relevant Functionality | Usage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `pallets/flask` | https://github.com/pallets/flask | Python web framework | BSD-3-Clause | Routing, Jinja2 templating, sessions, request/response handling | **Dependency** |
| `sergioteula/python-amazon-paapi` | https://github.com/sergioteula/python-amazon-paapi | Amazon PA-API 5.0 wrapper | MIT | Clean object-oriented interface for Amazon India (`IN`) product lookup & search | **Reference / Optional Dependency** |
| `micku7zu/vanilla-tilt.js` | https://github.com/micku7zu/vanilla-tilt.js | 3D card tilt effect | MIT | Smooth perspective-based mouse-tracking 3D tilt | **Reference** (lightweight custom JS/CSS implementation) |
| `chartjs/Chart.js` | https://github.com/chartjs/Chart.js | Data visualization | MIT | Responsive line charts for product price history | **Dependency** (CDN) |

## Evaluation Criteria
- **Maintenance & Stability:** All selected repositories are widely adopted, actively maintained, and compatible with Python 3.x and modern browsers.
- **Licensing:** All licenses (BSD-3-Clause, MIT) permit academic and commercial use with attribution.
- **Minimalism:** We avoid unnecessary heavy dependencies, implementing custom cursor, scroll-reveal (Intersection Observer), and 3D tilt effects natively in vanilla JavaScript.
