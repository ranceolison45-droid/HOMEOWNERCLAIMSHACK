import pandas as pd

def merge_property_owners(claims_file, owners_file, output_file, address_col_claims='address', address_col_owners='address'):
    """
    Merge claims data with property owner data on address.
    Args:
        claims_file (str): Path to claims CSV (filtered for region/companies).
        owners_file (str): Path to property owner CSV.
        output_file (str): Output CSV file.
        address_col_claims (str): Address column name in claims file.
        address_col_owners (str): Address column name in owners file.
    """
    claims = pd.read_csv(claims_file)
    owners = pd.read_csv(owners_file)

    # Standardize addresses to uppercase and strip whitespace
    claims[address_col_claims] = claims[address_col_claims].str.upper().str.strip()
    owners[address_col_owners] = owners[address_col_owners].str.upper().str.strip()

    merged = pd.merge(claims, owners, left_on=address_col_claims, right_on=address_col_owners, how='left')
    merged.to_csv(output_file, index=False)
    print(f"Merged data saved to {output_file}")

if __name__ == "__main__":
    # Example usage
    merge_property_owners(
        claims_file='dfw_claims_with_contacts.csv',
        owners_file='dfw_property_owners.csv',
        output_file='dfw_claims_with_owners.csv'
    )