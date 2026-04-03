import pandas as pd
import requests

URL = "https://docs.google.com/spreadsheets/d/1NYPD8dHFeFBhIuExzXMXYnUMJVEFyIMn/export?format=xlsx"

def download_data():
    print("Downloading dataset from Google Sheets...")
    # Follow redirects properly for Google Docs
    response = requests.get(URL, allow_redirects=True)
    response.raise_for_status()
    
    with open("dataset.xlsx", "wb") as f:
        f.write(response.content)
    print("Download complete.")
    
    print("Loading Candidate sheets...")
    df1 = pd.read_excel("dataset.xlsx", sheet_name="candidate dump 1")
    df2 = pd.read_excel("dataset.xlsx", sheet_name="candidate dump 2")
    candidates_df = pd.concat([df1, df2], ignore_index=True)
    # Simple cleaning (drop totally empty rows)
    candidates_df = candidates_df.dropna(how="all")
    print(f"Loaded {len(candidates_df)} candidates.")
    
    # Save as CSV for easier access down the line
    candidates_df.to_csv("candidates_cleaned.csv", index=False)
    print(f"Saved candidates_cleaned.csv with {len(candidates_df)} rows.")

    print("Loading Jobs sheet...")
    try:
        jobs_df = pd.read_excel("dataset.xlsx", sheet_name="Jobs")
        jobs_df = jobs_df.dropna(how="all")
        jobs_df.to_csv("jobs_cleaned.csv", index=False)
        print(f"Loaded {len(jobs_df)} jobs.")
    except Exception as e:
        print(f"Warning: could not read jobs sheet: {e}")

if __name__ == "__main__":
    download_data()
