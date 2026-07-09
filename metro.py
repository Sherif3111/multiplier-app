import pandas as pd
import numpy as np

def calculate_travel_multipliers(slate_df, gamma=0.005, kappa_east=0.06, kappa_west=0.04):
    """
    Calculates schedule-adjusted travel multipliers for a slate of matches.
    
    Parameters:
    slate_df (pd.DataFrame): DataFrame containing the match slate logistics.
    gamma (float): Transport coefficient (0.005 for charter, 0.008 for commercial).
    kappa_east (float): Circadian penalty coefficient for Eastward travel.
    kappa_west (float): Circadian penalty coefficient for Westward travel.
    """
    
    df = slate_df.copy()

    # 1. Calculate Distance Penalty (Df)
    # Applies non-linear fatigue only for flights longer than 3 hours
    df['flight_overage'] = np.maximum(0, df['flight_hours'] - 3)
    df['D_f'] = gamma * (df['flight_overage'] ** 1.5)

    # 2. Calculate Circadian Penalty (Cf)
    # Determine the correct directional coefficient
    # Assuming 'tz_crossed' is positive for Eastward, negative for Westward
    df['direction_coeff'] = np.where(df['tz_crossed'] > 0, kappa_east, 
                                     np.where(df['tz_crossed'] < 0, kappa_west, 0))
    
    # Absolute time zones crossed minus days acclimatized
    df['circadian_deficit'] = np.maximum(0, df['tz_crossed'].abs() - df['days_acclimatized'])
    df['C_f'] = df['direction_coeff'] * df['circadian_deficit']

    # 3. Calculate Total Stress Factor (TSF)
    df['TSF'] = df['D_f'] + df['C_f']

    # 4. Generate the Multipliers
    # Offensive expected output is discounted linearly by TSF
    df['M_off'] = 1 - df['TSF']
    
    # Defensive vulnerability scales at 1.25x the TSF due to cognitive/tracking fatigue
    df['M_def'] = 1 + (1.25 * df['TSF'])

    # Clean up intermediate calculation columns
    columns_to_keep = ['match_id', 'away_team', 'flight_hours', 'tz_crossed', 
                       'days_acclimatized', 'TSF', 'M_off', 'M_def']
    
    return df[columns_to_keep]

# ==========================================
# Example Usage: Passing a Matchday Slate
# ==========================================

if __name__ == "__main__":
    # Mock data structure for an upcoming tournament slate
    data = {
        'match_id': [101, 102, 103, 104],
        'away_team': ['Team A', 'Team B', 'Team C', 'Team D'],
        'flight_hours': [11.0, 2.5, 6.0, 14.0],
        'tz_crossed': [-4, 0, 3, 8], # Negative is Westward, Positive is Eastward
        'days_acclimatized': [2, 1, 4, 3]
    }
    
    slate_df = pd.DataFrame(data)
    
    # Run the calculator
    adjusted_slate = calculate_travel_multipliers(slate_df)
    
    print("--- Level 3 Logistical Multipliers ---")
    print(adjusted_slate.round(3).to_string(index=False))
