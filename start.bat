@echo off
title Amazon Web Scraper
echo Starting Amazon Web Scraper...
python -m pip install -q -r requirements.txt
start "" http://127.0.0.1:5000
python app.py
pause
