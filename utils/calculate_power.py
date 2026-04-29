def calculate_power(df, rider_weight, bike_weight, rolling_resistance_coefficient, cda=0.32):
    # Use speed and altitude to estimate power
    # Properties we care about:
    # - Gravitational energy
    # - Kinetic energy (with rotational inertia correction)
    # - Rolling resistance
    # - Air resistance (altitude-adjusted density)
    # Properties not in scope:
    # - Wind: no wind speed/direction data
    # - Drivetrain losses: assumed negligible

    g = 9.81  # m/s^2
    system_weight = rider_weight + bike_weight  # kg

    time_steps = df['timestamp'].diff().dt.total_seconds()

    # GPE = m * g * h
    gravitational_potential_energy = system_weight * g * df['altitude']
    delta_gravitational_potential_energy = gravitational_potential_energy.diff().fillna(0)
    df['gravitational_power'] = (delta_gravitational_potential_energy / time_steps).fillna(0)

    # Kinetic energy = 0.5 * m * v^2
    # 1.05 factor corrects for rotational inertia of wheels (~2kg rim mass at 2x translational velocity)
    effective_mass = system_weight * 1.05
    kinetic_energy = 0.5 * effective_mass * (df['speed'] ** 2)
    delta_kinetic_energy = kinetic_energy.diff().fillna(0)
    df['kinetic_power'] = (delta_kinetic_energy / time_steps).fillna(0)

    # Air density from ISA standard atmosphere formula, adjusted per-row by altitude
    air_density = 1.225 * ((1 - 0.0000226 * df['altitude']) ** 5.256)

    # Air resistance: F = 0.5 * rho * CdA * v^2  (CdA = frontal_area * drag_coefficient)
    # Rolling resistance: F = Crr * m * g
    air_resistance_force = 0.5 * air_density * cda * (df['speed'] ** 2)
    rolling_resistance_force = rolling_resistance_coefficient * system_weight * g
    df['frictional_power'] = (air_resistance_force + rolling_resistance_force) * df['speed']

    df['calculated_power'] = (
        df['gravitational_power'] +
        df['kinetic_power'] +
        df['frictional_power']
    )

    # Negative power = braking or noise; clip to zero
    df['calculated_power'] = df['calculated_power'].clip(lower=0)

    # Smooth with 5-sample rolling mean
    df['calculated_power'] = df['calculated_power'].rolling(window=10, min_periods=1).mean()

    # Normalized Power: 30s rolling avg -> raise to 4th power -> mean -> 4th root
    # Assumes ~1Hz recording (standard for GPS/power meters)
    rolling_30s = df['calculated_power'].rolling(window=30, min_periods=1).mean()
    normalized_power = float((rolling_30s ** 4).mean() ** 0.25)

    df['normalized_power'] = float((rolling_30s ** 4).mean() ** 0.25)

    return normalized_power
