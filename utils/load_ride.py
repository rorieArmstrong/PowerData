import os
import fitparse
import pandas as pd
import numpy as np
import gpxpy
import gpxpy.gpx

BASE_FOLDER = 'rides'

def load_fit_file(filename):
    path = os.path.join(BASE_FOLDER, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"File {filename} not found in {BASE_FOLDER}")
    fitfile = fitparse.FitFile(path)

    data = []
    record_types = {
        'timestamp',
        'position_lat', 'position_long', 'altitude',
        'power', 'heart_rate', 'cadence',
        'speed', 'distance', 'temperature',
        'gps_accuracy', 'grade',
        'enhanced_altitude', 'enhanced_speed',
    }

    types_found = set()
    for record in fitfile.get_messages("record"):
        # Records can contain multiple pieces of data (ex: timestamp, latitude, longitude, etc)
        point = {}

        for field in record:
            # Print the name and value of the data (and the units if it has any)
            if field.units:
                metric = field.name, field.units
            else:
                metric = field.name

            if metric not in types_found:
                types_found.add(metric)

            if field.name in record_types:
                point[field.name] = field.value

        data.append(point)

    df = pd.DataFrame(data)

    # Convert latitude and longitude from semi-circles to degrees
    # degrees = semicircles * (180 / 2^31)

    if 'position_lat' in df:
        df['position_lat'] = df['position_lat'].apply(
            lambda x: x * (180 / 2**31) if pd.notnull(x) else x
        )
    if 'position_long' in df:
        df['position_long'] = df['position_long'].apply(
            lambda x: x * (180 / 2**31) if pd.notnull(x) else x
        )

    # Fill columns with NA if they are not present in the data
    for col in record_types:
        if col not in df.columns:
            df[col] = None

    print(f"Types found in {filename}:")
    for metric in types_found:
        print(metric)
    print(f"Total records: {len(df)}")
    # Print the nth record (values at the start may be null)
    n = 10
    if len(df) > n:
        print(f"Record {n}:")
        print(df.iloc[n])
    return df

def load_gpx_file(filename):
    path = os.path.join(BASE_FOLDER, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"File {filename} not found in {BASE_FOLDER}")
    with open(path, 'r') as gpx:
        gpxfile = gpxpy.parse(gpx)

    data = []
    record_types = {
        'timestamp',
        'position_lat', 'position_long', 'altitude',
        'power', 'heart_rate', 'cadence',
        'speed', 'distance', 'temperature',
        'gps_accuracy', 'grade',
        'enhanced_altitude', 'enhanced_speed',
    }

    types_found = set()
    for track in gpxfile.tracks:
        for segment in track.segments:
            for point in segment.points:
                row = {
                    'timestamp': point.time,
                    'position_lat': point.latitude,
                    'position_long': point.longitude,
                    'altitude': point.elevation,
                    'heart_rate': None,
                    'cadence': None,
                    'temperature': None,
                    'power' : None,
                    'distance' : None,
                    'gps_accuracy' : None, 
                    'grade' : None,
                    'enhanced_altitude' : None, 
                    'enhanced_speed' : None
                }
            
                # Deeper parsing for Garmin extensions
                for ext in point.extensions:
                    # Iterate through children of the TrackPointExtension tag
                    for child in list(ext):
                        tag = child.tag
                        # Garmin tags often include the namespace URL in braces
                        if 'hr' in tag:
                            row['heart_rate'] = int(child.text)
                        elif 'cad' in tag:
                            row['cadence'] = int(child.text)
                        elif 'atemp' in tag:
                            row['temperature'] = float(child.text)
                        elif 'power' in tag:
                            row['power'] = float(child.text)

                data.append(row)

    df = pd.DataFrame(data)

    # Compute distance (m) and speed (m/s) from GPS coordinates and timestamps
    lat = np.radians(df['position_lat'])
    lon = np.radians(df['position_long'])
    dlat = lat.diff()
    dlon = lon.diff()
    a = np.sin(dlat / 2)**2 + np.cos(lat.shift()) * np.cos(lat) * np.sin(dlon / 2)**2
    segment_dist = 2 * 6_371_000 * np.arcsin(np.sqrt(a))
    delta_elev = df['altitude'].diff().fillna(0)
    segment_dist = np.sqrt(segment_dist**2 + delta_elev**2)
    df['distance'] = segment_dist.cumsum().fillna(0)
    delta_t = df['timestamp'].diff().dt.total_seconds()
    df['speed'] = (segment_dist / delta_t).fillna(0)

    # Fill columns with NA if they are not present in the data
    for col in record_types:
        if col not in df.columns:
            df[col] = None

    print(f"Types found in {filename}:")
    for metric in types_found:
        print(metric)
    print(f"Total records: {len(df)}")
    # Print the nth record (values at the start may be null)
    n = 10
    if len(df) > n:
        print(f"Record {n}:")
        print(df.iloc[n])
    return df

def load_file(filename):
    print(f"Loading file: {filename}")
    ext = os.path.splitext(filename)[1].lower()
    if ext == '.fit':
        return load_fit_file(filename)
    elif ext == '.gpx':
        return load_gpx_file(filename)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

def get_ride_files(filetype_filter="Both"):
    if not os.path.exists(BASE_FOLDER):
        return [], {}
    if filetype_filter == "Both":
        exts = ('.fit', '.gpx')
    elif filetype_filter == ".fit":
        exts = ('.fit',)
    else:
        exts = ('.gpx',)
    files = [
        f for f in os.listdir(BASE_FOLDER)
        if os.path.isfile(os.path.join(BASE_FOLDER, f)) and f.endswith(exts)
    ]
    # Map filename to full path
    file_map = {f: os.path.join(BASE_FOLDER, f) for f in files}
    return files, file_map
