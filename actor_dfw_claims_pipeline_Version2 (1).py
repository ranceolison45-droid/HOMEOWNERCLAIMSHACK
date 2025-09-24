import pandas as pd
import requests
import time

GOOGLE_MAPS_API_KEY = "YOUR_GOOGLE_MAPS_API_KEY"

# --- 1. Filter TDI Claims Data for DFW Counties ---
def filter_tdi_claims(input_file, counties):
    df = pd.read_csv(input_file)
    df_filtered = df[df['county'].isin(counties)]
    return df_filtered

# --- 2. Filter for Selected Companies ---
def filter_companies(claims_df, carrier_file):
    carriers = pd.read_csv(carrier_file)
    selected_companies = carriers['company_name'].unique()
    filtered = claims_df[claims_df['company_name'].isin(selected_companies)]
    return filtered, carriers

# --- 3. Merge Carrier Contact Info ---
def merge_contacts(claims_df, carriers):
    merged = claims_df.merge(carriers, on='company_name', how='left')
    return merged

# --- 4. Merge Property Owner Data by Address ---
def merge_property_owners(claims_with_contacts_df, owners_file, address_col_claims='address', address_col_owners='address'):
    owners = pd.read_csv(owners_file)
    # Standardize addresses to uppercase and strip whitespace
    claims_with_contacts_df[address_col_claims] = claims_with_contacts_df[address_col_claims].astype(str).str.upper().str.strip()
    owners[address_col_owners] = owners[address_col_owners].astype(str).str.upper().str.strip()
    merged = pd.merge(claims_with_contacts_df, owners, left_on=address_col_claims, right_on=address_col_owners, how='left')
    return merged

# --- 5. Geocode Addresses ---
def geocode_address(address, api_key):
    url = 'https://maps.googleapis.com/maps/api/geocode/json'
    params = {'address': address, 'key': api_key}
    resp = requests.get(url, params=params).json()
    if resp['status'] == 'OK' and len(resp['results']) > 0:
        result = resp['results'][0]
        formatted = result['formatted_address']
        lat = result['geometry']['location']['lat']
        lng = result['geometry']['location']['lng']
        return formatted, lat, lng
    return '', '', ''

def geocode_dataframe(df, address_col, api_key):
    df['gmaps_formatted_address'] = ''
    df['latitude'] = ''
    df['longitude'] = ''
    for idx, row in df.iterrows():
        address = row[address_col]
        if pd.notnull(address) and str(address).strip() != '':
            formatted, lat, lng = geocode_address(address, api_key)
            df.at[idx, 'gmaps_formatted_address'] = formatted
            df.at[idx, 'latitude'] = lat
            df.at[idx, 'longitude'] = lng
            print(f"Geocoded: {address} -> {formatted} ({lat}, {lng})")
            time.sleep(0.2)
    return df

# --- Pipeline Controller ---
def run_pipeline(
    tdi_claims_file,
    carrier_file,
    property_owner_file,
    output_file,
    address_col_claims='address',
    address_col_owners='address',
    counties=None,
    geocode=True
):
    if counties is None:
        counties = [
            'Dallas', 'Tarrant', 'Collin', 'Denton', 'Rockwall',
            'Kaufman', 'Ellis', 'Johnson', 'Parker', 'Wise', 
            'Hood', 'Somervell', 'Erath', 'Hunt', 'Navarro'
        ]
    # 1. Filter claims by region
    claims_dfw = filter_tdi_claims(tdi_claims_file, counties)

    # 2. Filter for selected companies
    claims_selected, carriers = filter_companies(claims_dfw, carrier_file)

    # 3. Merge in carrier contact info
    claims_with_contacts = merge_contacts(claims_selected, carriers)

    # 4. Merge property owner data
    claims_with_owners = merge_property_owners(
        claims_with_contacts, property_owner_file, address_col_claims, address_col_owners
    )

    # 5. Geocode addresses (optional)
    if geocode:
        claims_with_owners = geocode_dataframe(claims_with_owners, address_col_claims, GOOGLE_MAPS_API_KEY)

    # 6. Save output
    claims_with_owners.to_csv(output_file, index=False)
    print(f"Pipeline complete! Output saved to {output_file}")

if __name__ == "__main__":
    # Example usage
    run_pipeline(
        tdi_claims_file='tdi_claims_data.csv',
        carrier_file='texas_homeowner_insurers_starter.csv',
        property_owner_file='dfw_property_owners.csv',
        output_file='dfw_claims_with_contacts_owners_geocoded.csv',
        address_col_claims='address',  # Adjust if your column is named differently
        address_col_owners='address',  # Adjust if your column is named differently
        geocode=True
    )