import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# String parameters
L = 1.0  # m
c_left = 100  # m/s (left string, 0 <= x <= 0.5)
c_right = 150  # m/s (right string, 0.5 < x <= 1)
dx = 0.01  # m

#pt 2 params - composite string with different wave speeds
dt = dx / c_left  # s (set so r = 1 on left string)
r_left = 1.0
r_right = 1  # should be < 1

initial_type = "triangular"  # "gaussian"or "triangular"

boundary_type = "fixed"  #"fixed" or "open"

# pluck parameters
k = 1000  # m^-2
x0 = 0.3  # m
h = 0.3   # height for triangular pluck
d = 0.3   # position for triangular pluck

x = np.arange(0, L + dx, dx)
M = len(x) - 1

# Create r array for composite string
r = np.ones_like(x)
r[x > 0.5] = r_right

def initialize_displacement():
    """Initialize displacement for composite string."""
    if initial_type == "gaussian":
        y0 = np.exp(-k * (x - x0)**2)
    elif initial_type == "triangular":
        #two line segments meeting at peak
        y0 = np.zeros_like(x)
        left_idx = x <= d
        right_idx = x > d
        y0[left_idx] = (h / d) * x[left_idx]
        y0[right_idx] = h * (L - x[right_idx]) / (L - d)
    return y0

y = np.zeros((M + 1,))  # current time step
y_prev = np.zeros((M + 1,))  # previous time step
y_next = np.zeros((M + 1,))  # next time step

#initial displacement
y0 = initialize_displacement()
y[:] = y0


y_next[1:-1] = ((1 - r[1:-1]**2) * y[1:-1] + 
                (r[1:-1]**2 / 2) * (y[2:] + y[:-2]))

if boundary_type == "fixed":
    y_next[0] = 0
    y_next[-1] = 0
elif boundary_type == "open":
    # Open boundary: y[0,n] = y[1,n], y[-1,n] = y[-2,n]
    y_next[0] = y_next[1]
    y_next[-1] = y_next[-2]

y_prev[:] = y[:]
y[:] = y_next

t_max = 5.0  # total time
n_steps = int(t_max / dt)

# snapshots
snapshots = [y0.copy()]

for n in range(1, n_steps):
    # y[i,n+1] = 2(1-r^2)*y[i,n] - y[i,n-1] + r^2*(y[i+1,n] + y[i-1,n])
    y_next[1:-1] = ((2 * (1 - r[1:-1]**2) * y[1:-1] - y_prev[1:-1] + 
                     r[1:-1]**2 * (y[2:] + y[:-2])))
    
    if boundary_type == "fixed":
        y_next[0] = 0
        y_next[-1] = 0
    elif boundary_type == "open":
        # Open boundary: y[0,n] = y[1,n], y[-1,n] = y[-2,n]
        y_next[0] = y_next[1]
        y_next[-1] = y_next[-2]
    
    #next iteration
    y_prev[:] = y[:]
    y[:] = y_next


# animation
fig, ax = plt.subplots(figsize=(10, 6))

line, = ax.plot([], [], 'b-', linewidth=2)
time_text = ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=12)

ax.set_xlabel('position (m)')
ax.set_ylabel('displacement (m)')
ax.set_xlim(0, L)
ax.set_ylim(-1.2, 1.2)
ax.grid(True)
ax.set_title(f'r_left={r_left:.1f}, r_right={r_right:.2f}, {initial_type} pluck, {boundary_type} boundaries')

def init():
    line.set_data([], [])
    time_text.set_text('')
    return line, time_text

def animate(frame):
    line.set_data(x, snapshots[frame])
    time_text.set_text(f'Time: {frame * 10 * dt:.4f} s')
    return line, time_text

anim = FuncAnimation(fig, animate, init_func=init, frames=len(snapshots),
                     interval=50, blit=True, repeat=True)

plt.show()

