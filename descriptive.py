import pandas as pd
import requests
import json


with open ("./data/census/census_labels.json", "r", encoding="utf-8") as census:
    CENSUS_LABELS = json.load(census)

def pull_census_data(year:int, state:str, county:str) -> pd.DataFrame:
    url = f"https://api.census.gov/data/{year}/acs/acs5/profile"

    vars_only = [k for k in CENSUS_LABELS.keys() if k.startswith("DP")]
    keys_csv = ",".join(["NAME"] + vars_only)

    params = {
        "get": keys_csv,
        "for": county,
        "in":  state,
    }

    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()

    data = r.json()  # first row = headers, remaining rows = values
    df = pd.DataFrame(data[1:], columns=data[0])

    # rename to friendly column names
    df = df.rename(columns=CENSUS_LABELS)

    # convert numeric columns
    for col in df.columns:
        if col not in ["geography_name", "state_fips", "county_fips"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    
    df['year'] = year
    
    return df

if __name__ == "__main__":


    frames = []
    for yr in range(2010, 2024):  # 2020..2024
        inter_df = pull_census_data(yr, "state:45","county:057")  
        frames.append(inter_df)

    state_df = pd.concat(frames, ignore_index=True)

