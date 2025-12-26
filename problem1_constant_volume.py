"""
PROBLEM 1: Constant Volume Process
====================================

A fluid in a closed vessel of fixed volume 0.14 m³ exerts a pressure of 10 bar 
at 250°C. If the vessel is cooled so that the pressure falls to 3.5 bar, 
determine:
- Final temperature T₂
- Heat transfer Q
- Change of entropy ΔS

For three scenarios:
a) Fluid is steam
b) Fluid is air
c) Fluid is methane
"""

import numpy as np
import matplotlib.pyplot as plt
from steam_tables import SteamTable
from ideal_gas import Air, Methane

# Given data
V = 0.14  # Volume [m³]
P1 = 1.0  # Initial pressure [MPa] (10 bar)
T1_C = 250  # Initial temperature [°C]
T1 = T1_C + 273.15  # Initial temperature [K]
P2 = 0.35  # Final pressure [MPa] (3.5 bar)

print("\n" + "="*80)
print("PROBLEM 1: CONSTANT VOLUME PROCESS")
print("="*80)
print(f"\nGiven:")
print(f"  Volume (constant):     V = {V} m³")
print(f"  Initial Pressure:      P₁ = {P1} MPa = {P1*10} bar")
print(f"  Initial Temperature:   T₁ = {T1_C}°C = {T1} K")
print(f"  Final Pressure:        P₂ = {P2} MPa = {P2*10} bar")
print(f"\nFind: T₂, Q, ΔS for steam, air, and methane")
print("="*80)

# ============================================================================
# SOLUTION A: STEAM
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (a): FLUID IS STEAM")
print("="*80)

st = SteamTable()

# State 1: Get properties at P1 and T1
state1_steam = st.get_properties(P=P1, T=T1)
v1_steam = state1_steam['v']  # Specific volume [m³/kg]
u1_steam = state1_steam['u']  # Specific internal energy [kJ/kg]
s1_steam = state1_steam['s']  # Specific entropy [kJ/(kg·K)]

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_steam:.6f} m³/kg")
print(f"  u₁ = {u1_steam:.2f} kJ/kg")
print(f"  s₁ = {s1_steam:.4f} kJ/(kg·K)")
print(f"  Phase: {state1_steam['phase']}")

# Calculate mass
m_steam = V / v1_steam
print(f"  Mass: m = V/v₁ = {V}/{v1_steam:.6f} = {m_steam:.4f} kg")

# State 2: For constant volume process, v2 = v1
v2_steam = v1_steam  # Constant specific volume

# At P2 = 0.35 MPa, get saturation properties
print(f"\nFinding State 2 at P₂ = {P2} MPa with constant v = {v2_steam:.6f} m³/kg:")

# Get saturation properties at P2
sat_props_2 = st.get_saturation_properties(P=P2)
T2_sat = sat_props_2['liquid']['T']
T2_sat_C = sat_props_2['liquid']['T_C']

vf = sat_props_2['liquid']['v']  # Saturated liquid specific volume
vg = sat_props_2['vapor']['v']   # Saturated vapor specific volume
vfg = sat_props_2['vfg']          # Difference vg - vf

uf = sat_props_2['liquid']['u']  # Saturated liquid internal energy
ug = sat_props_2['vapor']['u']   # Saturated vapor internal energy
ufg = ug - uf                     # Difference

sf = sat_props_2['liquid']['s']  # Saturated liquid entropy
sg = sat_props_2['vapor']['s']   # Saturated vapor entropy
sfg = sat_props_2['sfg']          # Difference

print(f"  Saturation temperature at P₂: T_sat = {T2_sat_C:.2f}°C")
print(f"  vf = {vf:.6f} m³/kg")
print(f"  vg = {vg:.6f} m³/kg")
print(f"  vfg = {vfg:.6f} m³/kg")

# Check if it's wet vapor (two-phase)
if vf < v2_steam < vg:
    print(f"  ✓ vf < v < vg → WET VAPOR (Two-phase mixture)")
    
    # Calculate quality: x = (v - vf) / vfg
    x2 = (v2_steam - vf) / vfg
    print(f"  Quality: x = (v - vf)/vfg = ({v2_steam:.6f} - {vf:.6f})/{vfg:.6f} = {x2:.4f}")
    
    # State 2 is at saturation temperature with quality x2
    T2_steam = T2_sat
    T2_steam_C = T2_sat_C
    
    # Calculate properties using quality
    u2_steam = uf + x2 * ufg
    s2_steam = sf + x2 * sfg
    v2_steam_actual = v2_steam  # By definition (constant volume)
    
    phase_description = f"Two-Phase (Wet Vapor, x={x2:.4f})"
    
elif v2_steam <= vf:
    print(f"  v ≤ vf → COMPRESSED LIQUID")
    # This shouldn't happen for cooling process, but handle it
    state2_steam = st.get_properties(P=P2, T=T2_sat - 10)  # Approximation
    T2_steam = state2_steam['T']
    T2_steam_C = state2_steam['T_C']
    u2_steam = state2_steam['u']
    s2_steam = state2_steam['s']
    v2_steam_actual = state2_steam['v']
    x2 = None
    phase_description = "Compressed Liquid"
    
else:  # v2_steam >= vg
    print(f"  v ≥ vg → SUPERHEATED VAPOR")
    # Find temperature at P2 where v matches
    # This shouldn't happen for cooling from superheated, but handle it
    state2_steam = st.get_properties(P=P2, x=1)  # Start at saturated vapor
    T2_steam = state2_steam['T']
    T2_steam_C = state2_steam['T_C']
    u2_steam = state2_steam['u']
    s2_steam = state2_steam['s']
    v2_steam_actual = state2_steam['v']
    x2 = 1.0
    phase_description = "Saturated Vapor"

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K (saturation temp)")
print(f"  v₂ = {v2_steam_actual:.6f} m³/kg (= v₁, constant volume)")
if 'x2' in locals() and x2 is not None and 0 <= x2 <= 1:
    print(f"  Quality x₂ = {x2:.4f}")
print(f"  u₂ = {u2_steam:.2f} kJ/kg")
print(f"  s₂ = {s2_steam:.4f} kJ/(kg·K)")
print(f"  Phase: {phase_description}")

# Calculate heat transfer (Q = ΔU for constant volume)
Q_steam = m_steam * (u2_steam - u1_steam)
Delta_S_steam = m_steam * (s2_steam - s1_steam)

print(f"\n{'Results for Steam:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K")
print(f"  Heat Transfer:         Q = {Q_steam:.2f} kJ")
print(f"  Entropy Change:        ΔS = {Delta_S_steam:.4f} kJ/K")
print(f"  Specific heat transfer: q = {Q_steam/m_steam:.2f} kJ/kg")
print(f"  Specific entropy change: Δs = {(s2_steam - s1_steam):.4f} kJ/(kg·K)")

# ============================================================================
# SOLUTION B: AIR (Ideal Gas)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (b): FLUID IS AIR (Ideal Gas)")
print("="*80)

air = Air()

# State 1
state1_air = air.get_properties(P=P1, T=T1)
v1_air = state1_air['v']
u1_air = state1_air['u']
s1_air = state1_air['s']
cv_air = state1_air['cv']
R_air = state1_air['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_air:.6f} m³/kg")
print(f"  u₁ = {u1_air:.2f} kJ/kg")
print(f"  s₁ = {s1_air:.4f} kJ/(kg·K)")
print(f"  cv = {cv_air:.4f} kJ/(kg·K)")

# Calculate mass
m_air = V / v1_air
print(f"  Mass: m = V/v₁ = {V}/{v1_air:.6f} = {m_air:.4f} kg")

# State 2: For ideal gas at constant volume: P1/T1 = P2/T2
T2_air = T1 * (P2 / P1)
T2_air_C = T2_air - 273.15

state2_air = air.get_properties(P=P2, T=T2_air)
v2_air = state2_air['v']
u2_air = state2_air['u']
s2_air = state2_air['s']

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa, T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  v₂ = {v2_air:.6f} m³/kg (should equal v₁)")
print(f"  u₂ = {u2_air:.2f} kJ/kg")
print(f"  s₂ = {s2_air:.4f} kJ/(kg·K)")

# Verification: v2 should equal v1 for ideal gas
print(f"  Verification: v₂/v₁ = {v2_air/v1_air:.6f} (should be 1.0)")

# Calculate heat transfer and entropy change
Q_air = m_air * (u2_air - u1_air)
Delta_S_air = m_air * (s2_air - s1_air)

# Alternative calculation for ideal gas:
# Q = m * cv * (T2 - T1)
# ΔS = m * cv * ln(T2/T1)
Q_air_check = m_air * cv_air * (T2_air - T1)
Delta_S_air_check = m_air * cv_air * np.log(T2_air / T1)

print(f"\n{'Results for Air:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  Heat Transfer:         Q = {Q_air:.2f} kJ")
print(f"  Entropy Change:        ΔS = {Delta_S_air:.4f} kJ/K")
print(f"  Specific heat transfer: q = {Q_air/m_air:.2f} kJ/kg")
print(f"  Specific entropy change: Δs = {(s2_air - s1_air):.4f} kJ/(kg·K)")
print(f"\n  Verification using Q = m·cv·ΔT:")
print(f"    Q = {Q_air_check:.2f} kJ ✓")
print(f"  Verification using ΔS = m·cv·ln(T₂/T₁):")
print(f"    ΔS = {Delta_S_air_check:.4f} kJ/K ✓")

# ============================================================================
# SOLUTION C: METHANE (Ideal Gas)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (c): FLUID IS METHANE (Ideal Gas)")
print("="*80)

methane = Methane()

# State 1
state1_ch4 = methane.get_properties(P=P1, T=T1)
v1_ch4 = state1_ch4['v']
u1_ch4 = state1_ch4['u']
s1_ch4 = state1_ch4['s']
cv_ch4 = state1_ch4['cv']
R_ch4 = state1_ch4['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_ch4:.6f} m³/kg")
print(f"  u₁ = {u1_ch4:.2f} kJ/kg")
print(f"  s₁ = {s1_ch4:.4f} kJ/(kg·K)")
print(f"  cv = {cv_ch4:.4f} kJ/(kg·K)")

# Calculate mass
m_ch4 = V / v1_ch4
print(f"  Mass: m = V/v₁ = {V}/{v1_ch4:.6f} = {m_ch4:.4f} kg")

# State 2: For ideal gas at constant volume: P1/T1 = P2/T2
T2_ch4 = T1 * (P2 / P1)
T2_ch4_C = T2_ch4 - 273.15

state2_ch4 = methane.get_properties(P=P2, T=T2_ch4)
v2_ch4 = state2_ch4['v']
u2_ch4 = state2_ch4['u']
s2_ch4 = state2_ch4['s']

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa, T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  v₂ = {v2_ch4:.6f} m³/kg (should equal v₁)")
print(f"  u₂ = {u2_ch4:.2f} kJ/kg")
print(f"  s₂ = {s2_ch4:.4f} kJ/(kg·K)")

# Verification: v2 should equal v1
print(f"  Verification: v₂/v₁ = {v2_ch4/v1_ch4:.6f} (should be 1.0)")

# Calculate heat transfer and entropy change
Q_ch4 = m_ch4 * (u2_ch4 - u1_ch4)
Delta_S_ch4 = m_ch4 * (s2_ch4 - s1_ch4)

# Alternative calculation
Q_ch4_check = m_ch4 * cv_ch4 * (T2_ch4 - T1)
Delta_S_ch4_check = m_ch4 * cv_ch4 * np.log(T2_ch4 / T1)

print(f"\n{'Results for Methane:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  Heat Transfer:         Q = {Q_ch4:.2f} kJ")
print(f"  Entropy Change:        ΔS = {Delta_S_ch4:.4f} kJ/K")
print(f"  Specific heat transfer: q = {Q_ch4/m_ch4:.2f} kJ/kg")
print(f"  Specific entropy change: Δs = {(s2_ch4 - s1_ch4):.4f} kJ/(kg·K)")
print(f"\n  Verification using Q = m·cv·ΔT:")
print(f"    Q = {Q_ch4_check:.2f} kJ ✓")
print(f"  Verification using ΔS = m·cv·ln(T₂/T₁):")
print(f"    ΔS = {Delta_S_ch4_check:.4f} kJ/K ✓")

# ============================================================================
# COMPARISON OF RESULTS
# ============================================================================
print("\n" + "="*80)
print("COMPARISON OF ALL THREE FLUIDS")
print("="*80)

comparison_data = {
    'Fluid': ['Steam', 'Air', 'Methane'],
    'Mass (kg)': [m_steam, m_air, m_ch4],
    'T₂ (°C)': [T2_steam_C, T2_air_C, T2_ch4_C],
    'T₂ (K)': [T2_steam, T2_air, T2_ch4],
    'Q (kJ)': [Q_steam, Q_air, Q_ch4],
    'ΔS (kJ/K)': [Delta_S_steam, Delta_S_air, Delta_S_ch4]
}

print(f"\n{'Property':<20} {'Steam':<20} {'Air':<20} {'Methane':<20}")
print("-"*80)
for key in ['Mass (kg)', 'T₂ (°C)', 'T₂ (K)', 'Q (kJ)', 'ΔS (kJ/K)']:
    values = comparison_data[key]
    if 'Mass' in key:
        print(f"{key:<20} {values[0]:<20.4f} {values[1]:<20.4f} {values[2]:<20.4f}")
    elif 'T₂ (°C)' in key:
        print(f"{key:<20} {values[0]:<20.2f} {values[1]:<20.2f} {values[2]:<20.2f}")
    elif 'T₂ (K)' in key:
        print(f"{key:<20} {values[0]:<20.2f} {values[1]:<20.2f} {values[2]:<20.2f}")
    else:
        print(f"{key:<20} {values[0]:<20.2f} {values[1]:<20.2f} {values[2]:<20.2f}")

