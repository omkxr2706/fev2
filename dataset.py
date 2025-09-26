import pandas as pd
import numpy as np

# Number of data points per user
n_per_user = 5000
num_users = 20

all_data = []

for user_id in range(1, num_users + 1):
    n = n_per_user

    # Random user-specific parameters for variation
    user_speed_mean = np.random.uniform(30, 60)
    user_speed_std = np.random.uniform(5, 15)
    user_energy_cons_base = np.random.uniform(12, 22)
    user_battery_depletion = np.random.uniform(0.12, 0.30)
    user_acceleration_mean = np.random.uniform(0.5, 2)
    user_brake_intensity_mean = np.random.uniform(0.1, 0.4)

    timestamps = np.arange(0, n * 100, 100)

    # --- NEW: Random mode preference per user ---
    # Generate random probabilities for each mode, then normalize
    raw_probs = np.random.uniform(0.1, 1.0, size=3)
    mode_probs = raw_probs / raw_probs.sum()
    mode_codes = np.random.choice([0, 1, 2], size=n, p=mode_probs)
    mode_labels = np.array(['Normal', 'Sports', 'Economy'])
    mode = mode_labels[mode_codes]
    # --------------------------------------------

    # ... rest of your code unchanged ...
    
    speed_kmh = np.random.normal(
        loc=user_speed_mean + 10 * (mode_codes == 1) - 5 * (mode_codes == 2),
        scale=user_speed_std, size=n
    )
    speed_kmh = np.clip(speed_kmh, 0, 90)
    
    distance_km = np.cumsum(speed_kmh * (100 / 3600000))
    
    acceleration_mps2 = np.random.normal(
        loc=user_acceleration_mean + 0.5 * (mode_codes == 1),
        scale=0.5, size=n
    )
    acceleration_mps2 = np.clip(acceleration_mps2, -2, 4)
    
    brake_intensity = np.abs(np.random.normal(
        loc=user_brake_intensity_mean,
        scale=0.15, size=n
    ))
    brake_intensity = np.clip(brake_intensity, 0, 1)
    
    battery_level = 100 - (distance_km * user_battery_depletion)
    battery_level = np.maximum(battery_level, 0)
    
    energy_consumption = np.random.normal(
        loc=user_energy_cons_base + 8 * (mode_codes == 1) - 3 * (mode_codes == 2),
        scale=2, size=n
    )
    energy_consumption = np.clip(energy_consumption, 7, 28)
    
    regen_braking_usage = np.random.beta(a=2, b=7, size=n)
    
    lane_deviation = np.random.normal(loc=0.1, scale=0.18, size=n)
    lane_deviation = np.clip(lane_deviation, 0, 2)
    
    obstacle_distance = np.random.normal(loc=50, scale=30, size=n)
    obstacle_distance = np.clip(obstacle_distance, 0, 200)
    
    traffic_density = np.random.poisson(lam=15, size=n)
    
    weather_condition = np.random.choice(
        ['Clear', 'Rain', 'Fog', 'Cloudy'],
        p=[0.60, 0.15, 0.1, 0.15],
        size=n
    )
    
    road_type = np.random.choice(
        ['Highway', 'City', 'Rural', 'Tunnel'],
        p=[0.5, 0.4, 0.07, 0.03],
        size=n
    )
    
    steering_angle = np.random.normal(loc=0, scale=15, size=n)
    steering_angle = np.clip(steering_angle, -60, 60)
    
    reaction_time = np.random.normal(loc=600, scale=120, size=n)
    reaction_time = np.clip(reaction_time, 250, 3000)
    
    ADAS_output = np.random.choice([0, 1, 2], p=[0.93, 0.05, 0.02], size=n)
    
    soc_percent = battery_level
    
    df_user = pd.DataFrame({
        'user_id': user_id,
        'timestamp_ms': timestamps,
        'speed_kmh': speed_kmh,
        'acceleration_mps2': acceleration_mps2,
        'brake_intensity': brake_intensity,
        'battery_level': battery_level,
        'energy_consumption': energy_consumption,
        'regen_braking_usage': regen_braking_usage,
        'lane_deviation': lane_deviation,
        'obstacle_distance': obstacle_distance,
        'traffic_density': traffic_density,
        'weather_condition': weather_condition,
        'road_type': road_type,
        'steering_angle': steering_angle,
        'reaction_time': reaction_time,
        'ADAS_output': ADAS_output,
        'distance_km': distance_km,
        'soc_percent': soc_percent,
        'mode': mode
    })
    
    all_data.append(df_user)

df_all = pd.concat(all_data, ignore_index=True)

df_all.to_csv('synthetic_ev_telemetry_dataset_multiuser_v2.csv', index=False)
