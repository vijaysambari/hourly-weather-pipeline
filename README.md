Simple Hourly Weather ETL Pipeline

This is a beginner-friendly ETL (Extract, Transform, Load) data pipeline built with Python. It automatically fetches hourly weather data and saves it to a CSV file.

This project is designed to be a simple, clear, and practical example of a complete data pipeline, from data extraction to automated scheduling.

Project Overview

This script is designed to be run every hour by a task scheduler (like Windows Task Scheduler or cron). Each time it runs, it performs the following ETL process:

Extract: Connects to the free Open-Meteo API and pulls the full 24-hour forecast for a specific location (default is New York City).

Transform: Parses the raw JSON response from the API. It finds the data corresponding to the current hour and structures it into a clean, single-row format using the pandas library.

Load: Appends this single, clean row of hourly data to a CSV file named hourly_weather_data.csv. If the file doesn't exist, it creates it and adds the header row.

How to Use

Step 1: Prerequisites

Python 3.x installed on your machine.

The pip package manager.

Step 2: Clone or Download

First, get the code onto your machine. You can either download the files as a ZIP or use Git to clone the repository:

git clone [https://github.com/YOUR_USERNAME/hourly-weather-pipeline.git](https://github.com/YOUR_USERNAME/hourly-weather-pipeline.git)
cd hourly-weather-pipeline


(Remember to change YOUR_USERNAME!)

Step 3: Install Dependencies

This project relies on two external Python libraries: requests (for making API calls) and pandas (for transforming data).

The requirements.txt file lists these. You can install them easily by running this command in your terminal:

pip install -r requirements.txt


Step 4: Run the Pipeline Manually (Test)

Before you automate anything, you should test the script to make sure it works. Run the following command in your terminal:

python weather_pipeline.py


You should see print messages in your terminal confirming the "Extract", "Transform", and "Load" steps. After it finishes, check your project folder: a new file named hourly_weather_data.csv should have appeared!

Step 5: Automate the Pipeline

The goal of this pipeline is to run automatically. You must use your computer's built-in scheduler to run the script every hour.

On Windows: Use Task Scheduler.

Create a new task.

Set the Trigger to run daily, and in "Advanced settings," set it to "Repeat task every: 1 hour" for a duration of "Indefinitely."

Set the Action to "Start a program."

Program/script: C:\...your-path...\python.exe (the full path to your Python executable)

Add arguments: weather_pipeline.py (just the script name)

Start in: C:\...your-path...\my_weather_pipeline (the full path to the folder containing the script)

On Mac/Linux: Use cron.

Open your terminal and type crontab -e.

Add the following line to run the script at the top of every hour, replacing the paths with your own:

0 * * * * /usr/bin/python3 /home/your-user/my_weather_pipeline/weather_pipeline.py


Customization

Want to track weather for your city? It's easy!

Open weather_pipeline.py and change the CONFIGURATION variables at the top:

# --- 1. CONFIGURATION ---
LATITUDE = 40.71  # Change this to your city's latitude
LONGITUDE = -74.01 # Change this to your city's longitude
CITY_NAME = "Your_City_Name"
