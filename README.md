# Cycling Power Calculator

![Cycling Power Calculator Dashboard](assets/gradio_dashboard.jpg)

Cycling Power Calculator is an interactive application for analyzing cycling ride data from `.fit` and `.gpx` files. It allows you to visualize ride metrics, map your route, and estimate your cycling power output using a physics-based model. The app is built with [Gradio](https://gradio.app/) and [Plotly](https://plotly.com/python/), and is intended for cyclists, coaches, and enthusiasts who want to explore and compare real and calculated power data.

![Calculated Power](assets/gradio_calculated_power.jpg)


## Notice

Values for important physical constants like air density and drag coefficients are mostly chosen arbitrarily. The accuracy of the physics model may suffer under certain conditions.

This app was developed using a personal fit file. Assumptions about data field existence, units, and sample rate are engrained into the code. Your ride data may vary and the app may not work as expected. If you encounter issues, please open an issue on GitHub.

## Features

- Upload `.fit` or `.gpx` ride files, or select from the `rides` folder
- Filter the file list by type (`.fit`, `.gpx`, or both)
- Altitude profile for the full ride with index-based range sliders to zoom into a segment
- Ride summary bar: total time, distance, average speed, and average power
- Visualize ride metrics (heart rate, cadence, speed, power) over time for the selected segment
- Interactive ride map plotting GPS data
- Histograms for power and heart rate distributions
- Physics-based power estimation with customizable parameters:
  - Rider and bike weight
  - Tire type (road, gravel, MTB, touring) sets the rolling resistance coefficient
  - Riding position (upright, hoods, drops, aero, TT) sets the drag area (CdA)
- Calculated power breakdown: gravitational, kinetic, and frictional components
- Normalized Power displayed alongside average real and calculated power

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/royceschultz/Cycling-Power-Calculator.git
   cd Cycling-Power-Calculator
   ```

2. **Install Python dependencies:**
   Ensure python is installed on your system. This app was developed using Python 3.12.9.
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the Gradio app:**
   ```bash
   python gradio_app.py
   ```
   Alternatively, gradio supports hot reloading (great for development) with this command:
    ```bash
    gradio app gradio_app.py
    ```
   This will start a local web server and provide a link in your terminal (e.g., `http://127.0.0.1:7860/`).

2. **Using the App:**
   - Upload a `.fit` or `.gpx` ride file, or select one from the `rides` folder using the file type filter and radio buttons.
   - Use the Start/End Index sliders to focus on a specific segment of the ride.
   - Explore your ride data with interactive plots and maps.
   - Expand the "Calculate Estimated Power" accordion, set your rider weight, bike weight, tire type, and riding position, then click **Calculate Power** to estimate power output and compare it to your recorded power data.

## Project Structure

- `gradio_app.py` - Main Gradio app interface
- `gradio_components.py` - Plotly graph generation functions
- `utils/load_ride.py` - `.fit` and `.gpx` file parsing
- `utils/calculate_metrics.py` - Ride summary metrics (time, distance, speed, power)
- `utils/calculate_power.py` - Physics-based power estimation
- `requirements.txt` - Python dependencies

---

Details about previous iterations of this project can be found in [README.old.md](./README.old.md).


## Future Development
- Improve accuracy of physical constants (air density model, drivetrain losses)
- Power curve analysis


![Sunshine Canyon Road](assets/sunshine_canyon_road.jpg)
