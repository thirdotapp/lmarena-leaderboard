import pandas as pd
import glob
import pickle
from tqdm import tqdm
import json
import os

def extract_elo_from_dataframe(df_data):
    try:
        if 'leaderboard_table_df' in df_data:
            df = df_data['leaderboard_table_df']
            if isinstance(df, pd.DataFrame):
                elo_columns = [col for col in df.columns if 'elo' in col.lower() or 'rating' in col.lower()]
                if elo_columns:
                    elo_col = elo_columns[0]
                    return df[elo_col].to_dict()
        return None
    except Exception as e:
        print(f"Error extracting from DataFrame: {e}")
        return None

def main():
    pkl_files = glob.glob('./leaderboard-data/elo_results_*.pkl')
    
    if not pkl_files:
        print("No pickle files found in ./leaderboard-data/")
        return
    
    pkl_files.sort()
    latest_pkl_file = pkl_files[-1]
    
    print(f"Found {len(pkl_files)} pickle files")
    print(f"Processing only the latest file: {latest_pkl_file}")
    
    elo_results = {}
    
    pkl_file = latest_pkl_file
    date = os.path.basename(pkl_file)[12:-4]
    
    try:
        print(f"Loading {pkl_file}...")
        with open(pkl_file, 'rb') as f:
            data = pickle.load(f)
            elo_results[date] = data
            print(f"✓ Loaded {date}")
    except Exception as e:
        print(f"✗ Error loading {pkl_file}: {e}")
        return
    
    for date, elo in elo_results.items():
        print(f"\nProcessing date: {date}")
        print(f"Available keys: {list(elo.keys())}")
        
        categories = ['text', 'vision', 'image', 'image-edit']
        available_categories = [cat for cat in categories if cat in elo]
        
        for category in available_categories:
            os.makedirs(f'dist/{category}', exist_ok=True)
        
        total_files_created = 0
        category_counts = {}
        
        for category in available_categories:
            print(f"Processing {category} structure")
            category_files = 0
            
            for title, rating_data in elo[category].items():
                print(f"Processing {category}.{title}")
                
                extracted_ratings = extract_elo_from_dataframe(rating_data)
                
                if extracted_ratings:
                    output_file = f'dist/{category}/{title}.json'
                    with open(output_file, 'w') as f:
                        json.dump(extracted_ratings, f)
                    print(f"  ✓ Saved {output_file} with {len(extracted_ratings)} ratings")
                    category_files += 1
                    total_files_created += 1
                else:
                    print(f"  ✗ Could not extract ratings")
            
            category_counts[category] = category_files
        
        if total_files_created == 0:
            print(f"Unknown structure for date {date}: {list(elo.keys())}")
            return
        
        print(f"\nSuccessfully created {total_files_created} files:")
        for category, count in category_counts.items():
            print(f"  {category}: {count} files")
        print(f"Date processed: {date}")
        break

if __name__ == "__main__":
    main()
