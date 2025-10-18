import pandas as pd
import os

def clean_and_map_data():
    """
    This script prompts the user for a master and raw data Excel file,
    cleans the raw data, and maps data based on the user's specific logic.
    """
    print("--- Data Mapping Script (Custom Logic) ---")

    # 1. Get file paths from the user
    master_file_path = input("Enter the full path to your Master File (Excel): ").strip().strip("'\"")
    raw_data_file_path = input("Enter the full path to your Raw Data File (Excel): ").strip().strip("'\"")

    # Check if files exist
    if not os.path.exists(master_file_path):
        print(f"Error: Master file not found at '{master_file_path}'")
        return
    if not os.path.exists(raw_data_file_path):
        print(f"Error: Raw data file not found at '{raw_data_file_path}'")
        return

    try:
        # 2. Read the Excel files
        master_df = pd.read_excel(master_file_path)
        # Skip first 8 rows of raw data as before
        raw_df = pd.read_excel(raw_data_file_path, skiprows=8) 
        
        print("Files read successfully. Starting processing...")

        # 3. Clean and prepare the Raw Data
        
        # Drop rows where 'Enrollment No' is missing (can't be mapped)
        raw_df.dropna(subset=['Enrollment No'], inplace=True)

        # Convert key columns to strings in both dataframes to ensure matching
        master_df['erno'] = master_df['erno'].astype(str).str.strip()
        raw_df['Enrollment No'] = raw_df['Enrollment No'].astype(str).str.strip()
        
        # Keep only the *last* transaction for each student
        raw_df.drop_duplicates(subset=['Enrollment No'], keep='last', inplace=True)

        # 4. Create mapping dictionaries from the cleaned raw data
        # We create a lookup for each column the user wants to map
        amount_map = raw_df.set_index('Enrollment No')['Amount'].to_dict()
        ref_map = raw_df.set_index('Enrollment No')['Bank Reference No'].to_dict()
        type_map = raw_df.set_index('Enrollment No')['Category Name'].to_dict()
        status_map = raw_df.set_index('Enrollment No')['Status'].to_dict()

        # 5. Map data to the Master File based on YOUR rules
        print("Mapping data based on your specific rules...")
        
        # Use .map() to look up each 'erno' in the dictionaries created above
        master_df['AMOUNT'] = master_df['erno'].map(amount_map)
        master_df['epaymerchantorderno'] = master_df['erno'].map(ref_map)
        master_df['TYPE'] = master_df['erno'].map(type_map)
        master_df['FEES'] = master_df['erno'].map(status_map)

        # === Your Specific Rules ===
        # Set 'modifydate' to blank
        master_df['modifydate'] = '' 
        
        # Fill ERNO and NAME columns (as seen in your master file)
        master_df['ERNO'] = master_df['erno']
        master_df['NAME'] = master_df['name']
        
        # 6. Clean up the final mapped file
        # For students in master file but not raw file, fill with defaults
        master_df['AMOUNT'].fillna(0, inplace=True)
        master_df['epaymerchantorderno'].fillna('', inplace=True)
        master_df['TYPE'].fillna('', inplace=True)
        master_df['FEES'].fillna('Not Paid', inplace=True) # Assuming 'Not Paid' is a good default

        # 7. Save the final file as an Excel file
        output_filename = 'final_mapped_master_file.xlsx'
        master_df.to_excel(output_filename, index=False)

        print(f"\n✅ Success! \nYour new Excel file is ready: '{output_filename}'")
        print("Mapping complete according to your logic.")

    except pd.errors.EmptyDataError:
        print("Error: One of the files is empty.")
    except KeyError as e:
        print(f"Error: A required column is missing. Please check your files for column: {e}")
        print("This error means a column name in the script doesn't match your Excel file.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# Run the function
if __name__ == "__main__":
    clean_and_map_data()