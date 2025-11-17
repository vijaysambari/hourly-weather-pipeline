# --- 0. IMPORT LIBRARIES ---
# We are importing tools that other people built.

# 'requests' is a library used to send HTTP requests (like asking a website for data).
import requests

# 'pandas' is a powerful library for data analysis and manipulation. We use it to create a data table (called a DataFrame).
import pandas as pd

# 'os.path' helps us check things about the computer's file system, like "does this file already exist?"
import os.path

# 'datetime' from the 'datetime' library lets us get the current date and time.
from datetime import datetime

# --- 1. CONFIGURATION ---
# We put all our settings at the top so they are easy to change.

# The location we want to get weather for
LATITUDE = 40.71
LONGITUDE = -74.01
CITY_NAME = "New_York_City"

# The name of the file where we will save our final data
CSV_FILENAME = "hourly_weather_data.csv"

# --- 2. EXTRACT ---
# This function's job is to GET the raw data from the API.

def extract_weather_data(lat, lon):
    """Fetches weather data from the Open-Meteo API."""
    
    print(f"Extracting data for {CITY_NAME}...")
    
    # This is the base web address (URL) of the API.
    api_url = "https://api.open-meteo.com/v1/forecast"
    
    # This is a Python dictionary of "parameters" we will send to the API.
    # It's like filling out a form on a website.
    params = {
        "latitude": lat,         # The latitude we want to check
        "longitude": lon,        # The longitude we want to check
        "hourly": "temperature_2m,precipitation", # Ask for hourly data (temp and rain)
        "timezone": "auto",      # Tell the API to automatically use the correct timezone
        "forecast_days": 1       # Only get the forecast for today (all 24 hours)
    }
    
    # A 'try/except' block is a safety net. It "tries" to run the code.
    # If an error happens (like the internet is down), it "catches" it in the 'except' block.
    try:
        # This is the key line. We tell 'requests' to 'get' data from the URL and send our 'params'.
        response = requests.get(api_url, params=params)
        
        # This is a built-in safety check. If the API returned an error (like 404 or 500),
        # this line will automatically raise an error and jump to the 'except' block.
        response.raise_for_status()
        
        print("Data extraction successful.")
        
        # The API sends data in a format called JSON. 
        # '.json()' converts that raw text into a Python dictionary we can use.
        return response.json()
        
    except requests.exceptions.RequestException as e:
        # This block only runs if the 'try' block failed.
        print(f"Error during data extraction: {e}")
        # Return 'None' (nothing) to signal that the extraction failed.
        return None

# --- 3. TRANSFORM ---
# This function's job is to CLEAN the raw data.

def transform_weather_data(raw_data, city):
    """
    Cleans and structures the raw JSON data.
    This function finds the CURRENT HOUR's data from the 24-hour forecast.
    """
    print("Transforming data...")
    
    # Safety check: If the extraction failed ('raw_data' is None) or the 'hourly' key is missing,
    # we can't continue.
    if not raw_data or 'hourly' not in raw_data:
        print("Invalid raw data, skipping transformation.")
        return None

    try:
        # Get the 'hourly' section (which is a dictionary) from the raw data.
        hourly_data = raw_data['hourly']
        
        # --- This is the key logic for the hourly script ---
        
        # 1. Get the current time right now (e.g., 8:31 PM).
        now = datetime.now()
        
        # 2. Format it as a string to match the API's time format (e.g., '2025-11-16T20:00').
        # '%Y' = Year, '%m' = month, '%d' = day, '%H' = Hour (24-clock)
        current_hour_str = now.strftime('%Y-%m-%dT%H:00')
        
        # 3. Find the *position* (index) of our current hour string in the API's 'time' list.
        try:
            # The API gives a list: ['...T19:00', '...T20:00', '...T21:00']
            # .index() searches that list for our string ('...T20:00') and returns its position (e.g., 20).
            current_index = hourly_data['time'].index(current_hour_str)
        except ValueError:
            # This 'except' runs if our string (e.g., '...T20:00') wasn't found in the list.
            print(f"Could not find current hour {current_hour_str} in API data.")
            return None
            
        # 4. Use that index (e.g., 20) to get the data for the current hour.
        # We build a new, clean dictionary with only the data we want.
        transformed_data = {
            "city": city,
            "datetime": hourly_data['time'][current_index], # Get the 20th item from the 'time' list
            "temp_celsius": hourly_data['temperature_2m'][current_index], # Get the 20th item from the 'temperature_2m' list
            "precipitation_mm": hourly_data['precipitation'][current_index], # Get the 20th item from the 'precipitation' list
            "pipeline_run_timestamp": datetime.now().isoformat() # Add a timestamp of when we ran this
        }
        
        # Use pandas to turn our single dictionary into a 'DataFrame' (a data table).
        # We put [transformed_data] in brackets to tell pandas it's a single row.
        df = pd.DataFrame([transformed_data])
        
        # Set the 'datetime' column as the "index" or main identifier for this row.
        df = df.set_index('datetime')
        
        print(f"Data transformation successful for hour: {current_hour_str}")
        
        # Return the final, clean data table.
        return df
        
    except (KeyError, IndexError) as e:
        # This catches errors if the API data was missing a key (KeyError)
        # or if the index was out of bounds (IndexError).
        print(f"Error during data transformation: Missing expected data. {e}")
        return None

# --- 4. LOAD ---
# This function's job is to SAVE the clean data.

def load_data_to_csv(data_frame, filename):
    """Saves the transformed data to a CSV file."""
    
    print(f"Loading data to {filename}...")
    
    # Use 'os.path.exists' to check if the CSV file already exists.
    file_exists = os.path.exists(filename)
    
    try:
        if file_exists:
            # If the file *does* exist:
            # mode='a' means 'append'. Add this new row to the end of the file.
            # header=False means 'do NOT write the column names again'.
            data_frame.to_csv(filename, mode='a', header=False)
        else:
            # If the file *does NOT* exist:
            # mode='w' means 'write' (create a new file).
            # header=True means 'DO write the column names'.
            data_frame.to_csv(filename, mode='w', header=True)
            
        print("Data loaded successfully.")
        
    except Exception as e:
        # Catch any errors during file saving (e.g., file is open and locked).
        print(f"Error loading data to CSV: {e}")

# --- 5. THE PIPELINE (Orchestrator) ---
# This main function runs all our steps in the correct order.

def run_hourly_weather_pipeline():
    """Runs the entire ETL pipeline in order."""
    
    # Print start message
    print("---------------------------------")
    print(f"Running weather pipeline at {datetime.now()}")
    print("---------------------------------")
    
    # 1. EXTRACT
    # Call the extract function and save its output (the raw dictionary)
    raw_weather = extract_weather_data(LATITUDE, LONGITUDE)
    
    # 2. TRANSFORM
    # Only run this step IF the extraction was successful (raw_weather is not None)
    if raw_weather:
        clean_weather = transform_weather_data(raw_weather, CITY_NAME)
        
        # 3. LOAD
        # Only run this step IF the transformation was successful (clean_weather is not None)
        if clean_weather is not None:
            load_data_to_csv(clean_weather, CSV_FILENAME)
            
    # Print end message
    print("---------------------------------")
    print("Pipeline run finished.")
    print("---------------------------------")

# --- 6. The Entry Point ---
# This is a standard Python convention.
# The code inside this 'if' block only runs when you execute the script directly
# (e.g., by running 'python weather_pipeline.py').

if __name__ == "__main__":
    # This is the line that kicks everything off!
    run_hourly_weather_pipeline()