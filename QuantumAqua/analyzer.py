import pandas as pd
import time
import math

# --- Q-KMeans Configuration (Rohu Specific) ---

# Weighting factor for Ammonia, as it is highly toxic and should dominate clustering decisions
AMMONIA_WEIGHT = 20 
TEMP_SCALER = 0.1 # Scaling down Temp for deviation calculation sensitivity

# Define the reference centroids for the three clusters (simulating the Q-KMeans output)
CENTROIDS = {
    # Optimal for Rohu: 7.0-8.5 pH, >5mg/L DO, 25-32°C, < 0.1 ppm Ammonia
    'Healthy': {'pH': 7.8, 'DO': 6.0, 'Temp': 28.0, 'Ammonia_PPM': 0.05},
    # Stress zone: Low DO/pH, High Temp/Ammonia
    'AtRisk': {'pH': 6.5, 'DO': 3.5, 'Temp': 34.0, 'Ammonia_PPM': 0.8},
    # Lethal zone: Extreme values
    'Critical': {'pH': 5.5, 'DO': 2.0, 'Temp': 38.0, 'Ammonia_PPM': 2.0},
}

# --- Quantum-Enhanced K-Means Simulation Functions ---

def calculate_distance(readings, centroid):
    """
    Calculates Euclidean distance squared between a reading and a centroid.
    The distance is weighted to simulate the Quantum Metric's sensitivity, 
    especially towards high-risk parameters like Ammonia.
    """
    sum_of_squares = 0
    # pH, DO, and Temp are typically normalized, but we use weights for simulated Q-Metric impact
    sum_of_squares += (readings['pH'] - centroid['pH']) ** 2
    sum_of_squares += (readings['DO'] - centroid['DO']) ** 2
    sum_of_squares += (readings['Temp'] - centroid['Temp']) ** 2
    
    # Ammonia is a highly toxic, critical factor, so it is weighted heavily
    sum_of_squares += (readings['Ammonia_PPM'] - centroid['Ammonia_PPM']) ** 2 * AMMONIA_WEIGHT
    
    return sum_of_squares

def generate_rationale_and_advice(cluster, dominant_factor, dominant_value):
    """Generates XAI rationale and specific advice based on the cluster and risk factor."""
    advice = "Monitor all parameters closely."
    
    if cluster == 'Healthy':
        rationale = "All key parameters are within the optimal Quantum-KMeans cluster boundaries for Rohu."
        advice = "Maintain current feeding and flow rates. Rohu are thriving in this environment."
    elif cluster == 'AtRisk':
        rationale = f"Warning: {dominant_factor} ({dominant_value:.2f}) is approaching the stress threshold for Rohu."
        advice = "Immediate attention is required to stabilize the dominant factor."
        
        if dominant_factor == 'pH':
            advice = "Check water source alkalinity/acidity. Consider adding liming materials to stabilize pH."
        elif dominant_factor == 'DO':
            advice = "Verify aerator function and reduce feeding temporarily. Increase water circulation slightly."
        elif dominant_factor == 'Temp':
            advice = "Check cooling systems or increase shade. High temperatures increase Rohu's metabolic oxygen demand."
        elif dominant_factor == 'Ammonia_PPM':
            advice = "REDUCE FEEDING IMMEDIATELY. Perform a partial water change (10-20%) and check filtration."
            
    elif cluster == 'Critical':
        rationale = f"CRITICAL: {dominant_factor} ({dominant_value:.2f}) is in the lethal zone, posing an immediate survival threat to Rohu."
        advice = "IMMEDIATE EMERGENCY ACTION required!"
        
        if dominant_factor == 'pH':
            advice = "EMERGENCY water change (25-50%). Immediately treat with pH buffer/liming."
        elif dominant_factor == 'DO':
            advice = "EMERGENCY full-capacity aeration. Introduce pure oxygen if available. STOP feeding immediately."
        elif dominant_factor == 'Temp':
            advice = "EMERGENCY temperature reduction (cooling). Check equipment for failure. Increase water flow."
        elif dominant_factor == 'Ammonia_PPM':
            advice = "CRITICAL: Immediate large water change (50%+). STOP FEEDING. Apply ammonia neutralizer/binders immediately."
            
    return rationale, advice

def qk_means_cluster(readings):
    """
    Simulates the clustering and provides XAI rationale.
    Returns: cluster_key, rationale, advice, dominant_factor, min_distance
    """
    best_cluster = 'Healthy'
    min_distance = float('inf')

    # 1. Cluster Assignment based on minimum distance
    for key, centroid in CENTROIDS.items():
        distance = calculate_distance(readings, centroid)
        if distance < min_distance:
            min_distance = distance
            best_cluster = key
            
    # 2. Generate XAI rationale based on the dominant deviation from 'Healthy'
    healthy_centroid = CENTROIDS['Healthy']
    
    # Calculate deviations. Ammonia is critical, so its deviation is measured directly.
    # Temp is scaled for sensitivity against other factors.
    deviations = {
        'pH': abs(readings['pH'] - healthy_centroid['pH']),
        'DO': abs(readings['DO'] - healthy_centroid['DO']),
        'Temp': abs(readings['Temp'] - healthy_centroid['Temp']) * TEMP_SCALER, 
        'Ammonia_PPM': abs(readings['Ammonia_PPM'] - healthy_centroid['Ammonia_PPM']) * AMMONIA_WEIGHT,
    }

    # Find the parameter with the largest deviation (the dominant risk factor)
    dominant_factor = max(deviations, key=deviations.get)
    dominant_value = readings[dominant_factor]
    
    rationale, advice = generate_rationale_and_advice(best_cluster, dominant_factor, dominant_value)
    
    return best_cluster, rationale, advice, dominant_factor, min_distance

def run_simulation(file_path='rohu_data.csv'):
    """Reads the CSV file and simulates a real-time stream analysis."""
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"ERROR: The file '{file_path}' was not found.")
        print("Please ensure 'rohu_data.csv' is in the same directory as this script.")
        return

    # Assuming 4 ponds and 6 time steps (24 total rows)
    num_time_steps = len(df) // 4
    
    print("-" * 75)
    print(" Rohu Aquaculture Quantum AI Stream Analyzer Started")
    print("-" * 75)

    for i in range(num_time_steps):
        print(f"\n--- TIME STEP {i+1} ---")
        
        # Select the 4 rows corresponding to the current time step
        start_row = i * 4
        current_readings = df.iloc[start_row:start_row + 4]
        
        for index, row in current_readings.iterrows():
            pond_name = row['Pond']
            
            # Prepare readings dictionary
            readings = {
                'pH': row['pH'], 
                'DO': row['DO'], 
                'Temp': row['Temp'], 
                'Ammonia_PPM': row['Ammonia_PPM']
            }
            
            # Run the simulated Q-KMeans analysis
            cluster, rationale, advice, dominant_factor, min_distance = qk_means_cluster(readings)

            # --- Display Farmer Dashboard Output ---
            print(f"\n[{pond_name.upper()} | {cluster.upper()}]")
            print(f"  READINGS: pH:{readings['pH']:.2f} | DO:{readings['DO']:.2f} mg/L | Temp:{readings['Temp']:.1f}°C | Ammonia:{readings['Ammonia_PPM']:.2f} ppm")
            print(f"  ADVICE: {advice}")
            
            # --- Display XAI Rationale ---
            print("  [AI RATIONALE]")
            print(f"    Cluster: {cluster}")
            print(f"    Dominant Risk: {dominant_factor} (Value: {dominant_value:.2f})")
            print(f"    Q-Metric Distance: {min_distance:.4f} (closest to {cluster} centroid)")
            print(f"    Justification: {rationale}")
        
        # Simulate real-time delay
        if i < num_time_steps - 1:
            time.sleep(1) # Wait 1 second before next time step

    print("\n" + "-" * 75)
    print("Simulation Complete. Looping back to initial data point.")

if __name__ == "__main__":
    # Ensure pandas is installed: pip install pandas
    run_simulation()
