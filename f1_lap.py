import fastf1 as ff1
import plotly.graph_objects as go
import numpy as np
from matplotlib import cm

# -----------------------------
# Parameters
# -----------------------------
year = 2025
wknd = 9
ses = 'R'
driver = 'HAM'
colormap = cm.get_cmap('plasma')

# -----------------------------
# Load session and fastest lap
# -----------------------------
session = ff1.get_session(year, wknd, ses)
session.load()
weekend = session.event

lap = session.laps.pick_driver(driver).pick_fastest()
telemetry = lap.telemetry

x = telemetry['X'].to_numpy()
y = telemetry['Y'].to_numpy()
speed = telemetry['Speed'].to_numpy()

# -----------------------------
# Normalize speed for colormap
# -----------------------------
norm_speed = (speed - speed.min()) / (speed.max() - speed.min())
colors = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)'
          for r, g, b, a in colormap(norm_speed)]

# -----------------------------
# Create figure
# -----------------------------
fig = go.Figure()

# Track outline
fig.add_trace(go.Scatter(
    x=x, y=y, mode='lines',
    line=dict(color='gray', width=16),
    hoverinfo='skip'
))

# Full speed-colored trail
for i in range(len(x)-1):
    fig.add_trace(go.Scatter(
        x=x[i:i+2], y=y[i:i+2], mode='lines',
        line=dict(color=colors[i], width=5),
        hoverinfo='skip',
        showlegend=False
    ))

# Initial car marker with **white speed text**
fig.add_trace(go.Scatter(
    x=[x[0]], y=[y[0]], mode='markers+text',
    marker=dict(size=12, color='white', line=dict(color='black', width=2)),
    text=[f"{speed[0]:.1f} km/h"],
    textposition="top center",
    textfont=dict(color='white', size=14),  # <-- make speed text white
    name='Car',
    hovertemplate=f"Speed: {speed[0]:.1f} km/h<br>X: {x[0]:.1f}<br>Y: {y[0]:.1f}"
))

# Index of the car trace (last one)
car_index = len(fig.data)-1

# -----------------------------
# Create frames (update only the car trace)
# -----------------------------
frames = []
for i in range(len(x)):
    frames.append(go.Frame(
        data=[go.Scatter(
            x=[x[i]], y=[y[i]],
            text=[f"{speed[i]:.1f} km/h"],
            textfont=dict(color='white', size=14)  # <-- white speed text in frames
        )],
        name=str(i),
        traces=[car_index]  # update only the car trace
    ))

fig.frames = frames

# -----------------------------
# Animation buttons
# -----------------------------
fig.update_layout(
    title=f"{weekend.name} {year} - {driver} - Animated Lap with Speed",
    title_font=dict(size=24),
    xaxis_visible=False,
    yaxis_visible=False,
    plot_bgcolor='black',
    paper_bgcolor='black',
    width=1200,
    height=700,
    updatemenus=[dict(
        type="buttons",
        buttons=[
            dict(label="Play",
                 method="animate",
                 args=[None, {"frame": {"duration": 50, "redraw": True}, "fromcurrent": True}]),
            dict(label="Pause",
                 method="animate",
                 args=[[None], {"frame": {"duration": 0, "redraw": False}, "mode": "immediate"}])
        ]
    )]
)

fig.show()
