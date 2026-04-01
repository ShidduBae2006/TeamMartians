from fastapi import FastAPI
import numpy as np
# Global storage for current satellite positions
# Format: { "sat_1": [x, y, z, vx, vy, vz], ... }
current_fleet_state = {}


app = FastAPI()

# --- 1. PHYSICS ENGINE (The Math) ---
def xyz_to_latlon(x, y, z):
    # Calculate radius from center
    r = np.sqrt(x**2 + y**2 + z**2)
    
    # Latitude: arcsin of (z/r), converted to degrees
    lat = np.degrees(np.arcsin(z / r))
    
    # Longitude: arctan of (y/x), converted to degrees
    lon = np.degrees(np.arctan2(y, x))
    
    return lat, lon

def get_j2_acceleration(r_vector):
    # Paste the J2 math code I gave you here! [cite: 66, 67]
    mu = 398600.4418 
    Re = 6378.137
    J2 = 1.08263e-3
    r_mag = np.linalg.norm(r_vector)
    x, y, z = r_vector
    
    # 1. Standard Central Gravity Acceleration
    a_grav = - (mu / r_mag**3) * r_vector
    
    # 2. J2 Perturbation Acceleration (The 'Earth Bulge' effect)
    factor = (1.5) * J2 * mu * (Re**2) / (r_mag**5)
    z_ratio = (z**2) / (r_mag**2)
    
    aj2_x = x * factor * (5 * z_ratio - 1)
    aj2_y = y * factor * (5 * z_ratio - 1)
    aj2_z = z * factor * (5 * z_ratio - 3)
    
    a_j2 = np.array([aj2_x, aj2_y, aj2_z])
    
    return a_grav + a_j2

def propagate_orbit(state_vector, dt):
    def derivatives(state):
        r = state[:3]
        v = state[3:]
        a = get_j2_acceleration(r)
        return np.concatenate([v, a])

    # RK4 implementation
    k1 = derivatives(state_vector)
    k2 = derivatives(state_vector + (dt/2)*k1)
    k3 = derivatives(state_vector + (dt/2)*k2)
    k4 = derivatives(state_vector + dt*k3)
    
    return state_vector + (dt/6)*(k1 + 2*k2 + 2*k3 + k4)

# --- 2. THE API DOORS (The Communication) ---
@app.post("/api/telemetry")
async def receive_telemetry(data: dict):
    objects = data.get("objects", [])
    for obj in objects:
        obj_id = obj.get("id")
        # Save the state: [x, y, z, vx, vy, vz]
        state = [obj['x'], obj['y'], obj['z'], obj['vx'], obj['vy'], obj['vz']]
        current_fleet_state[obj_id] = state
    
    return {"status": "ACK", "processed_count": len(objects)}

@app.post("/api/maneuver/schedule")
async def schedule_maneuver(data: dict):
    sat_id = data.get("id")
    
    if sat_id not in current_fleet_state:
        return {"status": "FAILED", "reason": "Satellite ID not found"}

    # 1. Get current state [x, y, z, vx, vy, vz]
    state = np.array(current_fleet_state[sat_id])
    pos = state[:3]
    vel = state[3:]
    
    # 2. Calculate the Transverse (T) unit vector
    # The transverse direction is the direction of the velocity vector
    v_mag = np.linalg.norm(vel)
    t_unit_vector = vel / v_mag
    
    # 3. Apply the Delta-V (0.05 km/s)
    delta_v_mag = 0.05
    new_vel = vel + (t_unit_vector * delta_v_mag)
    
    # 4. Update the state in our global memory
    new_state = np.concatenate([pos, new_vel])
    current_fleet_state[sat_id] = new_state.tolist()
    
    return {
        "status": "SUCCESS", 
        "msg": f"Maneuver executed for {sat_id}",
        "new_velocity_mag": np.linalg.norm(new_vel)
    }
@app.post("/api/simulate/step")
async def simulate_step(data: dict):
    dt = data.get("dt", 60)  # Time step in seconds
    
    for sat_id, state in current_fleet_state.items():
        # Update each satellite using RK4
        new_state = propagate_orbit(np.array(state), dt)
        current_fleet_state[sat_id] = new_state.tolist()
        
    return {
        "status": "SUCCESS",
        "simulated_time_elapsed": dt,
        "updated_count": len(current_fleet_state)
    }
@app.get("/api/status")
async def get_status():
    satellites_list = []
    
    for sat_id, state in current_fleet_state.items():
        # state is [x, y, z, vx, vy, vz]
        lat, lon = xyz_to_latlon(state[0], state[1], state[2])
        
        satellites_list.append({
            "id": sat_id,
            "lat": lat,
            "lon": lon,
            "fuel": 100.0  # Placeholder for fuel
        })
        
    return {"satellites": satellites_list}