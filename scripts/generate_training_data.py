"""
Generate Synthetic Historical Booking Dataset

This script generates a synthetic dataset of historical bookings for training
the booking confirmation prediction model.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import uuid

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)


def generate_synthetic_bookings(num_records=500):
    """
    Generate synthetic historical booking data
    
    Features:
    - days_until_departure: Days between booking and travel (1-30)
    - occupancy_rate: Current bus occupancy at time of booking (0.0-1.0)
    - day_of_week: Day of week for travel (0=Monday, 6=Sunday)
    - month: Month of travel (1-12)
    - segment_popularity: Popularity score of route segment (0.0-1.0)
    - is_weekend: Whether travel is on weekend (0 or 1)
    - season: Season of travel (0=winter, 1=spring, 2=summer, 3=fall)
    
    Target:
    - booking_confirmed: Whether booking was confirmed (1) or cancelled/no-show (0)
    
    Patterns:
    - Higher occupancy → higher confirmation probability
    - Closer to departure → higher confirmation probability
    - Weekends → higher confirmation probability
    - Peak season (summer) → higher confirmation probability
    - Popular segments → higher confirmation probability
    
    Args:
        num_records: Number of booking records to generate
        
    Returns:
        DataFrame with synthetic booking data
    """
    data = []
    
    for _ in range(num_records):
        # Generate features
        days_until_departure = random.randint(1, 30)
        occupancy_rate = random.uniform(0.0, 1.0)
        day_of_week = random.randint(0, 6)
        month = random.randint(1, 12)
        segment_popularity = random.uniform(0.3, 1.0)
        
        # Derived features
        is_weekend = 1 if day_of_week >= 5 else 0
        season = (month % 12 + 3) // 3  # 0=winter, 1=spring, 2=summer, 3=fall
        
        # Calculate confirmation probability based on patterns
        base_prob = 0.5
        
        # Occupancy effect: higher occupancy → higher confirmation
        occupancy_effect = occupancy_rate * 0.3
        
        # Days until departure effect: closer to departure → higher confirmation
        days_effect = (30 - days_until_departure) / 30 * 0.2
        
        # Weekend effect
        weekend_effect = 0.1 if is_weekend else 0
        
        # Season effect: summer (2) has highest confirmation
        season_effect = 0.1 if season == 2 else 0
        
        # Segment popularity effect
        popularity_effect = segment_popularity * 0.15
        
        # Calculate final probability
        confirmation_prob = base_prob + occupancy_effect + days_effect + weekend_effect + season_effect + popularity_effect
        confirmation_prob = min(max(confirmation_prob, 0.1), 0.95)  # Clamp between 0.1 and 0.95
        
        # Generate target based on probability
        booking_confirmed = 1 if random.random() < confirmation_prob else 0
        
        # Add record
        data.append({
            'booking_id': str(uuid.uuid4()),
            'days_until_departure': days_until_departure,
            'occupancy_rate': round(occupancy_rate, 3),
            'day_of_week': day_of_week,
            'month': month,
            'segment_popularity': round(segment_popularity, 3),
            'is_weekend': is_weekend,
            'season': season,
            'booking_confirmed': booking_confirmed
        })
    
    return pd.DataFrame(data)


def main():
    """Generate and save synthetic training data"""
    print("Generating synthetic historical booking dataset...")
    
    # Generate 500 records
    df = generate_synthetic_bookings(500)
    
    # Display statistics
    print(f"\nDataset Statistics:")
    print(f"Total records: {len(df)}")
    print(f"Confirmed bookings: {df['booking_confirmed'].sum()} ({df['booking_confirmed'].mean()*100:.1f}%)")
    print(f"Cancelled/No-show: {(1-df['booking_confirmed']).sum()} ({(1-df['booking_confirmed'].mean())*100:.1f}%)")
    
    print(f"\nFeature Statistics:")
    print(df.describe())
    
    print(f"\nConfirmation rate by feature:")
    print(f"Weekend vs Weekday:")
    print(df.groupby('is_weekend')['booking_confirmed'].mean())
    print(f"\nBy Season:")
    print(df.groupby('season')['booking_confirmed'].mean())
    
    # Save to CSV
    output_file = 'data/training_data.csv'
    df.to_csv(output_file, index=False)
    print(f"\nDataset saved to {output_file}")
    
    # Also save feature names for reference
    feature_columns = [
        'days_until_departure', 'occupancy_rate', 'day_of_week',
        'month', 'segment_popularity', 'is_weekend', 'season'
    ]
    
    with open('data/feature_columns.txt', 'w') as f:
        f.write('\n'.join(feature_columns))
    
    print("Feature columns saved to data/feature_columns.txt")


if __name__ == "__main__":
    main()
