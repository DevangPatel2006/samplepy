import pandas as pd
import os

def find_missing_students():
    """
    Finds students who paid in the raw data file
    but are not listed in the master file.
    """
    print("--- Diagnostic: Find Missing Students ---")

    # 1. Get file paths from the user
    master_file_path = input("Enter the path to your Master File (Excel): ").strip().strip("'\"")
    raw_data_file_path = input("Enter the path to your Raw Data File (Excel): ").strip().strip("'\"")

    if not os.path.exists(master_file_path) or not os.path.exists(raw_data_file_path):
        print("Error: One or both files not found.")
        return

    try:
        # 2. Read both Excel files
        master_df = pd.read_excel(master_file_path)
        raw_df = pd.read_excel(raw_data_file_path, skiprows=8)
        print("Files read successfully...")

        # 3. Get all unique enrollment numbers from the Master File
        # Convert to string and strip whitespace, just like in the mapping script
        master_ernos = set(master_df['erno'].astype(str).str.strip())
        print(f"Found {len(master_ernos)} total students in your Master File.")

        # 4. Get all students from Raw Data who paid successfully
        raw_df.dropna(subset=['Enrollment No', 'Status'], inplace=True)
        
        # Clean the 'Status' column
        cleaned_status = raw_df['Status'].astype(str).str.strip().str.lower()
        
        # Filter for *only* successful payments
        successful_df = raw_df[cleaned_status == 'completed successfully']

        # Get unique enrollment numbers from the *successful* payments
        # Convert to string and strip whitespace
        successful_ernos = set(successful_df['Enrollment No'].astype(str).str.strip())
        print(f"Found {len(successful_ernos)} unique students who paid successfully in the Raw Data File.")

        # 5. Find the difference
        # These are the students in the "successful" list but NOT in the "master" list
        missing_students = successful_ernos.difference(master_ernos)
        
        missing_count = len(missing_students)

        print("\n--- Results ---")
        if missing_count > 0:
            print(f"✅ I found {missing_count} students who paid successfully but are NOT in your Master File.")
            print("This is why they were not mapped. Here are their Enrollment Numbers:")
            
            # Save the list to a file
            output_filename = 'missing_from_master.txt'
            with open(output_filename, 'w') as f:
                for erno in missing_students:
                    f.write(erno + '\n')
                    print(erno)
            print(f"\nA full list has been saved to '{output_filename}' for your review.")
            
        else:
            print("✅ All students who paid successfully were found in the Master File.")

    except KeyError as e:
        print(f"Error: A required column is missing. Please check your files for column: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# Run the function
if __name__ == "__main__":
    find_missing_students()