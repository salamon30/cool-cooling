
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from sklearn.metrics import mean_squared_error
import io
import matplotlib.patches as patches
import imageio
import tempfile
import os
import subprocess
import time
import uuid
import random

# 8 FAN COIL DRAWING FUNCTION (8'li yapıyoruz)
def draw_cad_bobin_8fan(ax, temp, fan_percent, angle=0, temp_min=320, temp_max=423):
    # --- Coil (horizontal cylinder, on the left side of the screen, fully visible) ---
    cmap = plt.get_cmap('coolwarm')
    norm_temp = (temp - temp_min) / (temp_max - temp_min)
    color = cmap(norm_temp)
    # Coil body(önemli)
    bobin_x = 0.12
    bobin_y = 0.42
    bobin_w = 0.40
    bobin_h = 0.16
    ax.add_patch(plt.Rectangle((bobin_x, bobin_y), bobin_w, bobin_h, color=color, ec='black', lw=2, zorder=1))
    # Windings
    for i in np.linspace(bobin_x+0.02, bobin_x+bobin_w-0.02, 10):
        ax.add_patch(patches.Arc((i, 0.5), 0.15, 0.15, theta1=90, theta2=270, color='black', lw=1, zorder=2))
    # Left and right headers
    ax.add_patch(patches.Ellipse((bobin_x, 0.5), 0.18, 0.18, color=color, ec='black', lw=2, zorder=3))
    ax.add_patch(patches.Ellipse((bobin_x+bobin_w, 0.5), 0.18, 0.18, color=color, ec='black', lw=2, zorder=3))

    # Coil temperature label (top) 
    ax.text(bobin_x+0.5*bobin_w, 0.80, f"{temp:.1f} K", ha='center', va='center',
            fontsize=20, color='white', weight='bold', zorder=10,
            bbox=dict(facecolor='black', alpha=0.7, boxstyle='round,pad=0.4'))

    # --- Average fan percentage label (below coil) ---
    ax.text(bobin_x+0.5*bobin_w, 0.25, f"Average Fan: %{fan_percent:.1f}", ha='center', va='center',
            fontsize=16, color='black', weight='bold', zorder=11,
            bbox=dict(facecolor='white', alpha=0.7, boxstyle='round,pad=0.3'))

    # --- 8 Fans: 4x2 (2 columns, 4 rows), to the right of the coil, spaced and away from coil ---
    fan_centers = []
    x_start = bobin_x + bobin_w + 0.10  # Fans start more to the right
    y_start = 0.18
    x_gap = 0.14
    y_gap = 0.19
    for row in range(4):
        for col in range(2):
            x = x_start + col * x_gap
            y = y_start + row * y_gap
            fan_centers.append((x, y))

    for (x0, y0) in fan_centers:
        # Fan hub
        ax.add_patch(plt.Circle((x0, y0), 0.045, color='silver', ec='black', lw=2, zorder=5))
        # Fan blades
        for j in range(4):
            theta = angle + j * np.pi/2
            x1 = x0 + 0.07 * np.cos(theta)
            y1 = y0 + 0.07 * np.sin(theta)
            ax.plot([x0, x1], [y0, y1], color='gray', lw=3, zorder=6)
            ax.add_patch(plt.Circle((x1, y1), 0.018, color='gray', ec='black', lw=1, zorder=7))

    ax.set_xlim(0, 1)
    ax.set_ylim(0.05, 0.95)
    ax.axis('off')
    ax.set_title('8-Fan Coil Cooling (Digital Twin)', fontsize=17, weight='bold')

# Page configuration
st.set_page_config(page_title="Coil Cooling Digital Twin", layout="wide")
st.title("🔬 Coil Cooling Digital Twin and Model Validation")
st.markdown("""
#### Fan-Controlled Cooling Simulation with Digital Twin Approach  
**Advanced Programming Course Project**  
**Developed by:** Recep Ulas Uzun  
📅 **Date:** December 2025
""")

# --- Project Mission at the top ---
st.markdown("""
<div style='background-color:#e3f2fd; padding:18px; border-radius:10px; margin-bottom:15px;'>
    <h3 style='margin-bottom:0;'>🌐 <b>Project Mission</b></h3>
    <span style='font-size:16px;'>
    This project demonstrates how digital twins can optimize coil cooling systems in real time, bridging the gap between physical assets and their virtual counterparts.
    </span>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    # st.image("/Users/recepuzun/Desktop/bobin.png", caption="Digital Twin Schematic", use_container_width=True)  # Removed as requested
    st.markdown("## 🧠 What is a Digital Twin?")
    st.info(
        "A digital twin is a virtual representation of a physical system, "
        "enabling real-time monitoring, simulation, and optimization."
    )
    st.markdown("### 🚀 Key Benefits")
    st.markdown(
        """
        - **Real-time monitoring & control**
        - **Predictive maintenance**
        - **Performance optimization**
        - **Data-driven decision making**
        """
    )
    st.markdown("### 🌀 How does it work?")
    st.markdown(
        """
        1. **Data Collection**
        2. **Model Validation**
        3. **Real-Time Simulation**
        4. **Visualization & Optimization**
        """
    )
    st.markdown("---")
    st.markdown("#### 💡 *Tip*")
    st.success("Compare real and simulated data side by side for deeper insights!")
    st.markdown("---")
    st.info("Did you know? Digital twins are used in aerospace, manufacturing, and smart cities!")
    st.markdown("---")
    st.info("Where can this be used? This digital twin approach can be applied in HVAC, power plants, and smart manufacturing for real-time optimization and predictive maintenance.")
    st.markdown("---")
    st.markdown("**Advanced Programming Course Project**")
    st.markdown("**Developed by:** Recep Ulas Uzun")
    st.markdown("📅 **Date:** December 2025")

tab1, tab2 = st.tabs(["Model Validation", "Digital Twin Simulation"])

# --- MODEL VALIDATION TAB ---
with tab1:
    st.header("📊 Model Validation")
    st.info("""This section allows you to validate the digital twin model with real-world data. Upload your measurements and compare them with the simulation results.""")
    st.markdown("<br>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("📂 Upload your Excel file (Real data)", type=["xlsx"], key="validasyon")
    if uploaded_file:
        try:
            df = pd.read_excel(uploaded_file, engine='openpyxl')
        except Exception as e:
            try:
                # Try with xlrd engine as fallback
                df = pd.read_excel(uploaded_file, engine='xlrd')
            except:
                st.error(f"❌ Could not read Excel file! Error: {str(e)}")
                st.stop()
        
        # If file has 5 columns: use columns 2 (Timestamp), 3 (Value), 4 (Tarih/Fan)
        if len(df.columns) >= 5:
            df = df.iloc[:, [2, 3, 4]].copy()
            df.columns = ['Date', 'Value', 'fan_average']
        # If file has 4 columns: use columns 1 (Date), 2 (Value), 3 (fan_average)
        elif len(df.columns) >= 4:
            df = df.iloc[:, [1, 2, 3]].copy()
            df.columns = ['Date', 'Value', 'fan_average']
        # If file has 3 columns: use all 3 columns
        else:
            df = df.iloc[:, :3].copy()
            df.columns = ['Value', 'Date', 'fan_average']
        
        # Convert Date first (before numeric conversions)
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        
        # Convert numeric columns - only if they're not datetime
        try:
            # Check if Value column is numeric, if not try to convert
            if not pd.api.types.is_numeric_dtype(df['Value']):
                df['Value'] = pd.to_numeric(df['Value'].astype(str).str.replace(',', '.'), errors='coerce')
            else:
                df['Value'] = pd.to_numeric(df['Value'], errors='coerce')
        except:
            st.error("❌ Value column could not be converted to numeric!")
            st.stop()
        
        try:
            # Check if fan_average column is numeric, if not try to convert
            if not pd.api.types.is_numeric_dtype(df['fan_average']):
                df['fan_average'] = pd.to_numeric(df['fan_average'].astype(str).str.replace(',', '.'), errors='coerce')
            else:
                df['fan_average'] = pd.to_numeric(df['fan_average'], errors='coerce')
        except:
            st.error("❌ Fan average column could not be converted to numeric!")
            st.stop()
        df = df.dropna(subset=['Date'])
        
        if len(df) == 0:
            st.error("❌ Date column is empty or invalid! Please upload a file with valid dates.")
            # Re-read original file for debug
            df_debug = pd.read_excel(uploaded_file)
            # Show debug information automatically (expanded)
            with st.expander("🔍 Debug Information (Click to see details)", expanded=True):
                st.write("**Uploaded file structure:**")
                st.write(f"Number of columns: {len(df_debug.columns)}")
                st.write(f"Column names: {list(df_debug.columns)}")
                st.write("**First 10 rows of the file:**")
                st.dataframe(df_debug.head(10))
                
                # Show date column details
                if len(df_debug.columns) >= 2:
                    date_col_idx = 1 if len(df_debug.columns) >= 4 else 1
                    st.write(f"**Date column (column {date_col_idx+1}) details:**")
                    st.write(f"Data type: {df_debug.iloc[:, date_col_idx].dtype}")
                    st.write(f"First 10 values: {df_debug.iloc[:10, date_col_idx].tolist()}")
                    st.write(f"Sample values (as string): {[str(x) for x in df_debug.iloc[:5, date_col_idx].tolist()]}")
                    
                    # Try to show what pandas sees
                    try:
                        test_dates = pd.to_datetime(df_debug.iloc[:, date_col_idx], errors='coerce')
                        st.write(f"**Parsed dates (first 5):** {test_dates.head().tolist()}")
                        st.write(f"**Number of valid dates:** {test_dates.notna().sum()} out of {len(test_dates)}")
                    except Exception as e:
                        st.write(f"**Error parsing dates:** {str(e)}")
            st.info("💡 Tip: Your Excel file should have columns in this order: Column 1: Index (optional), Column 2: Date/Time, Column 3: Temperature value, Column 4: Fan percentage")
        else:
            df['seconds'] = (df['Date'] - df['Date'].iloc[0]).dt.total_seconds()
            st.success("✅ Data successfully loaded!")

            with st.expander("🔧 Input Parameters", expanded=True):
                col1, col2 = st.columns(2)
                with col1:
                    hours = st.number_input("Cooling time (hours)", min_value=0.0, value=23.0, step=0.01,
                                           help="Enter time in decimal hours (e.g., 23.40 for 23 hours and 24 minutes)")
                    T0 = st.number_input("Initial temperature (°C)", value=float(df['Value'].iloc[0]))
                with col2:
                    T_target = st.number_input("Target temperature (°C)", value=40.0)
                    T_env = st.number_input("Ambient temperature (°C)", value=25.0)

            if T0 < T_target:
                st.error("🚫 Initial temperature must be greater than target temperature!")
            elif st.button("🚀 Calculate"):
                # Model function
                def improved_cooling_step(T_prev, fan, T_env, dt, k_base, k_fan):
                    k = k_base + k_fan * (fan / 100)
                    return T_env + (T_prev - T_env) * np.exp(-k * dt)

                # Loss function
                def loss(params):
                    k_base, k_fan = params
                    T_pred = [df['Value'].iloc[0]]
                    for i in range(1, len(df)):
                        T_prev = T_pred[-1]
                        fan = df['fan_average'].iloc[i]
                        dt = df['seconds'].iloc[i] - df['seconds'].iloc[i-1]
                        T_pred.append(improved_cooling_step(T_prev, fan, T_env, dt, k_base, k_fan))
                    return np.mean((df['Value'] - T_pred) ** 2)

                # Parameter estimation
                initial_guess = [0.00001, 0.0002]
                bounds = [(1e-7, 0.01), (1e-7, 0.01)]
                result = minimize(loss, initial_guess, bounds=bounds, method='L-BFGS-B')
                k_base_fit, k_fan_fit = result.x

                st.info(f"📌 Fitted parameters: k_base = {k_base_fit:.6f}, k_fan = {k_fan_fit:.6f}")

                # Optimal fan calculation
                t_target = hours * 3600
                def fan_loss(fan):
                    T_pred = T_env + (T0 - T_env) * np.exp(-(k_base_fit + k_fan_fit * (fan/100)) * t_target)
                    return abs(T_pred - T_target)

                result = minimize(fan_loss, [50], bounds=[(0, 100)])
                optimal_fan = result.x[0]

                if optimal_fan > 90:
                    st.warning("⚠️ Fan percentage is too high! You can select a longer time or lower target temperature.")
                elif optimal_fan < 10:
                    st.info("ℹ️ Fan percentage is very low, system is operating efficiently.")

                st.success(f"🎯 Required average fan percentage to reach target temperature: **%{optimal_fan:.2f}**")

                # Graph: Real vs Predicted
                T_pred = [df['Value'].iloc[0]]
                for i in range(1, len(df)):
                    T_prev = T_pred[-1]
                    fan = df['fan_average'].iloc[i]
                    dt = df['seconds'].iloc[i] - df['seconds'].iloc[i-1]
                    T_pred.append(improved_cooling_step(T_prev, fan, T_env, dt, k_base_fit, k_fan_fit))

                mse = mean_squared_error(df['Value'], T_pred)

                # Store all results in session state after calculations are complete
                st.session_state.calculation_complete = True
                st.session_state.T_pred = T_pred
                st.session_state.optimal_fan = optimal_fan
                st.session_state.mse = mse
                st.session_state.df = df
                st.session_state.k_base_fit = k_base_fit
                st.session_state.k_fan_fit = k_fan_fit
                st.session_state.t_target = t_target
                st.session_state.T_env = T_env
                st.session_state.T0 = T0
                st.session_state.T_target = T_target

                # Tabbed results
                tabv1, tabv2 = st.tabs(["Real vs Model", "Optimal Fan Curve"])
                with tabv1:
                    st.write(f"📉 Model Error (MSE): **{mse:.4f}**")
                st.markdown("""
                <div style='background-color:#e0f7fa; padding:10px; border-radius:8px; margin-bottom:10px; font-size:16px;'>
                <b>Real vs Digital Twin:</b> The black curve shows real measured data, while the blue curve shows the digital twin's prediction. The closer they match, the more accurate your model!
                </div>
                """, unsafe_allow_html=True)
                fig1, ax1 = plt.subplots(figsize=(10, 5))
                ax1.plot(df['seconds']/3600, df['Value'], label='Real Temperature', color='black')
                ax1.plot(df['seconds']/3600, T_pred, label='Model Prediction (Fit)', color='blue', alpha=0.7)
                ax1.axhline(y=T_target, color='red', linestyle='--', label='Target Temperature')
                ax1.set_xlabel('Time (hours)')
                ax1.set_ylabel('Temperature (°C)')
                ax1.set_title('Real vs Digital Twin: Temperature Curve')
                ax1.legend()
                ax1.grid(True)
                st.pyplot(fig1)

                with tabv2:
                    t = np.linspace(0, t_target, 1000)
                T_curve = T_env + (T0 - T_env) * np.exp(-(k_base_fit + k_fan_fit * (optimal_fan/100)) * t)
                fig2, ax2 = plt.subplots(figsize=(10, 5))
                ax2.plot(t/3600, T_curve, label='Predicted Temperature (Optimal Fan)', color='green')
                ax2.axhline(y=T_target, color='r', linestyle='--', label='Target Temperature')
                ax2.set_xlabel('Time (hours)')
                ax2.set_ylabel('Temperature (°C)')
                ax2.set_title('Cooling Curve with Optimal Fan Percentage')
                ax2.legend()
                ax2.grid(True)
                st.pyplot(fig2)

                # Excel output
                results_df = pd.DataFrame({
                'Time (s)': df['seconds'],
                'Real Temperature': df['Value'],
                'Model Prediction': T_pred
                })

                excel_buffer = io.BytesIO()
                results_df.to_excel(excel_buffer, index=False)
                st.download_button(
                label="📥 Download Prediction Data (Excel)",
                data=excel_buffer.getvalue(),
                file_name="prediction_results.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

# --- DIGITAL TWIN TAB ---
with tab2:
    st.header("🤖 Digital Twin Simulation")
    st.info("""This section lets you run a real-time simulation of the physical system using the digital twin. Enter your parameters and visualize the results instantly!""")
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        T0 = st.number_input("Initial temperature (K)", value=423, key="dt_T0", help="The starting temperature of the coil in Kelvin.")
        st.caption(f"= {T0 - 273.15:.2f} °C")
        T_env = st.number_input("Ambient temperature (K)", value=298, key="dt_Tenv", help="Ambient temperature in Kelvin.")
        st.caption(f"= {T_env - 273.15:.2f} °C")
    with col2:
        T_target = st.number_input("Target temperature (K)", value=320, key="dt_Ttarget", help="The desired final temperature in Kelvin.")
        st.caption(f"= {T_target - 273.15:.2f} °C")
        hours = st.number_input("Cooling time (hours)", min_value=0.0, value=23.0, step=0.01, key="dt_hours",
                              help="Enter time in decimal hours (e.g., 23.40 for 23 hours and 24 minutes)")

    # Start simulation button
    if st.button("🚀 Start Simulation"):
        if T0 < T_target:
            st.error("🚫 Initial temperature must be greater than target temperature!")
        else:
            # 1. Write parameters to file
            input_path = "/Users/recepuzun/Desktop/input_for_matlab.txt"
            with open(input_path, "w") as f:
                f.write(f"{T0}\n{T_target}\n{T_env}\n{hours}\n")
            st.info("Parameters sent to MATLAB, starting simulation...")

            # 2. Start MATLAB
            with st.spinner("Simulation running, please wait..."):
                subprocess.run([
                    "/Applications/MATLAB_R2024b.app/bin/matlab", "-batch",
                    "run('/Users/recepuzun/Documents/MATLAB/run_simulink.m')"
                ])

            # 3. Wait for and read result
            output_path = "/Users/recepuzun/Documents/MATLAB/output_from_matlab.txt"
            timeout = 120  # seconds
            waited = 0
            while not os.path.exists(output_path) and waited < timeout:
                time.sleep(1)
                waited += 1

            if not os.path.exists(output_path):
                st.error("❌ Simulation result not found! There might be an error in MATLAB.")
            else:
                # Save simulation results to session state
                df = pd.read_csv(output_path, sep="\t", names=["T_measured", "fan_percent"])
                st.session_state.simulation_data = df
                st.session_state.simulation_complete = True

    # Show animation if simulation is complete
    if "simulation_complete" in st.session_state and st.session_state.simulation_complete:
        df = st.session_state.simulation_data
        
        # --- GRAPHS and METRICS ---
        fig2, ax1 = plt.subplots(figsize=(10, 5))
        ax1.plot(df["T_measured"], label="Temperature (K)", color='blue')
        ax2 = ax1.twinx()
        ax2.plot(df["fan_percent"], color="green", label="Fan (%)")
        ax1.set_xlabel("Time (step)")
        ax1.set_ylabel("Temperature (K)")
        ax1.set_title("Digital Twin: Temperature and Fan Percentage Over Time")
        fig2.legend(loc="upper right")
        st.pyplot(fig2)

        # --- METRICS ---
        final_temp = df["T_measured"].iloc[-1]
        final_fan = df["fan_percent"].iloc[-1]
        avg_fan = df["fan_percent"].mean()

        col1, col2, col3 = st.columns(3)
        col1.metric("🌀 Average Fan %", f"%{avg_fan:.2f}")
        col2.metric("🌡️ Final Temp", f"{final_temp:.2f} K")
        col3.metric("🎯 Target Temp", f"{T_target:.2f} K")
        st.markdown("<br>", unsafe_allow_html=True)
        # --- Simulation Complete Box ---
        st.success("✅ Simulation Complete! All results and animation below.")

        # --- SMOOTH ANIMATION: GIF (Bu değişecek son hali için şirkete gösterilmeli)
        st.subheader("Coil & Fan Animation (Smooth)")

        sim_speed = st.slider("Animation Speed (frames/sec)", min_value=2, max_value=30, value=10, key="gif_speed")
        N = len(df)
        step_size = max(1, N // 100)
        temp = df["T_measured"].values[::step_size]
        fan = df["fan_percent"].values[::step_size]
        N = len(temp)

        # --- Animation creation and replay button ---
        colA, colB = st.columns([1,1])
        with colA:
            play = st.button("▶️ Create/Replay Animation", key="gif_create", use_container_width=True)
        with colB:
            reset = st.button("🔄 Reset Animation", key="gif_reset", use_container_width=True)

        # --- Reset operation ---
        if reset:
            if "gif_bytes" in st.session_state:
                del st.session_state.gif_bytes
            st.session_state.gif_ready = False
            st.rerun()

        # --- Create and show animation ---
        if play:
            st.markdown(
                """
                <script>
                window.location.hash = '#gif_anim';
                </script>
                <a id="gif_anim"></a>
                """,
                unsafe_allow_html=True
            )
            with st.spinner("Preparing animation..."):
                with tempfile.TemporaryDirectory() as tmpdir:
                    gif_path = f"{tmpdir}/bobin_fan_anim.gif"
                    images = []
                    for i in range(N):
                        fig, ax = plt.subplots(figsize=(8, 6), dpi=180)
                        draw_cad_bobin_8fan(ax, temp[i], fan[i], angle=2*np.pi*i/20)
                        fig.tight_layout()
                        fig.canvas.draw()
                        image = np.asarray(fig.canvas.buffer_rgba())
                        images.append(image)
                        plt.close(fig)
                    imageio.mimsave(gif_path, images, duration=1/sim_speed)
                    with open(gif_path, "rb") as f:
                        gif_bytes = f.read()
                    st.session_state.gif_bytes = gif_bytes

        if "gif_bytes" in st.session_state and st.session_state.gif_bytes is not None:
            st.image(
                st.session_state.gif_bytes,
                caption="8-Fan Coil & Fan Animation (Smooth GIF)",
                use_container_width=True
            )

        # --- Check if target reached ---
        if abs(final_temp - T_target) < 1:
            st.success("🎯 Target temperature successfully reached!")
        elif final_temp > T_target + 1:  # Only show warning if really above target
            st.warning("⚠️ Target temperature not reached. Fan limit or model parameters may be insufficient.")

        # --- DOWNLOAD RESULTS ---
        excel_buffer = io.BytesIO()
        # Add accurate time in minutes column to the DataFrame for download
        df_download = df.copy()
        N = len(df_download)
        total_minutes = hours * 60
        if N > 1:
            df_download.insert(0, 'Time (min)', np.linspace(0, total_minutes, N))
        else:
            df_download.insert(0, 'Time (min)', [0])
        df_download.to_excel(excel_buffer, index=False)
        st.download_button(
            label="📥 Download Simulation Results (Excel)",
            data=excel_buffer.getvalue(),
            file_name="digital_twin_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.markdown("""
        <div style='background-color:#fff3e0; padding:10px; border-radius:8px; margin-bottom:10px; font-size:16px;'>
        <b>Below you see a real-time animation of the coil and fans, colored by temperature and fan speed.</b>
        </div>
        """, unsafe_allow_html=True)

        # --- Legend Box ---
        st.markdown("""
        <div style='background-color:#f1f8e9; padding:10px; border-radius:8px; margin-bottom:10px; font-size:15px;'>
        <b>Legend:</b><br>
        <span style='color:#1976d2;'>Blue</span> = Low temperature<br>
        <span style='color:#d32f2f;'>Red</span> = High temperature<br>
        <span style='color:#388e3c;'>Green</span> = Fan speed<br>
        <span style='color:#757575;'>Gray</span> = Fan blades<br>
        <b>Icons:</b> 🌀 Fan, 🌡️ Temperature, 🎯 Target
        </div>
        """, unsafe_allow_html=True)

# --- Footer ---
st.markdown("""
---
<div style='text-align:center; color:gray; font-size:15px; margin-top:20px;'>
Advanced Programming Course Project<br>
Developed by Recep Ulas Uzun<br>
December 2025
</div>
""", unsafe_allow_html=True)

st.markdown("---")
st.info("This application provides an integrated interface for both model validation and digital twin simulation.")
