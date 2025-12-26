"""
PROBLEM 2: Constant Pressure Process
======================================

A mass of 0.2 kg of fluid initially at a temperature of 165°C expands reversibly
at a constant pressure of 7 bar until the volume is doubled.

Determine:
- Final temperature T₂
- Work done W
- Heat transfer Q

For three scenarios:
a) Fluid is steam with initial dryness fraction x₁ = 0.7
b) Fluid is air
c) Fluid is methane
"""

import numpy as np
import matplotlib.pyplot as plt
from steam_tables import SteamTable
from ideal_gas import Air, Methane

# Given data
m = 0.2  # Mass [kg]
T1_C = 165  # Initial temperature [°C]
T1 = T1_C + 273.15  # Initial temperature [K]
P = 0.7  # Constant pressure [MPa] (7 bar)
V_ratio = 2.0  # V₂/V₁ = 2 (volume doubles)

print("\n" + "="*80)
print("PROBLEM 2: CONSTANT PRESSURE PROCESS")
print("="*80)
print(f"\nGiven:")
print(f"  Mass:                  m = {m} kg")
print(f"  Initial Temperature:   T₁ = {T1_C}°C = {T1} K")
print(f"  Pressure (constant):   P = {P} MPa = {P*10} bar")
print(f"  Volume ratio:          V₂/V₁ = {V_ratio}")
print(f"\nFind: T₂, W (work), Q (heat transfer) for steam, air, and methane")
print("="*80)

# ============================================================================
# SOLUTION A: STEAM with initial quality x₁ = 0.7
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (a): FLUID IS STEAM (Initial quality x₁ = 0.7)")
print("="*80)

st = SteamTable()

# State 1: Two-phase mixture at P and T₁ with x₁ = 0.7
x1 = 0.7  # Initial dryness fraction

# Get saturation properties at P
sat_props_1 = st.get_saturation_properties(P=P)
T1_sat_C = sat_props_1['liquid']['T_C']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P} MPa, T₁ = {T1_C}°C")
print(f"  Saturation temperature at {P} MPa: {T1_sat_C:.2f}°C")

# Check if T1 matches saturation temperature
if abs(T1_C - T1_sat_C) > 1:
    print(f"  Note: Given T₁ ({T1_C}°C) ≠ T_sat ({T1_sat_C:.2f}°C)")
    print(f"  For two-phase mixture, T = T_sat. Using T_sat = {T1_sat_C:.2f}°C")
    T1_C = T1_sat_C
    T1 = T1_C + 273.15

# Get properties using P and quality
state1_steam = st.get_properties(P=P, x=x1)
v1_steam = state1_steam['v']
u1_steam = state1_steam['u']
h1_steam = state1_steam['h']
s1_steam = state1_steam['s']

print(f"  Quality x₁ = {x1}")
print(f"  v₁ = {v1_steam:.6f} m³/kg")
print(f"  u₁ = {u1_steam:.2f} kJ/kg")
print(f"  h₁ = {h1_steam:.2f} kJ/kg")
print(f"  s₁ = {s1_steam:.4f} kJ/(kg·K)")

# Calculate initial volume
V1_steam = m * v1_steam
print(f"  V₁ = m·v₁ = {m} × {v1_steam:.6f} = {V1_steam:.6f} m³")

# State 2: Volume doubles at constant pressure
V2_steam = V_ratio * V1_steam
v2_steam = V2_steam / m

print(f"\nState 2 (Final):")
print(f"  P₂ = {P} MPa (constant pressure)")
print(f"  V₂ = 2V₁ = {V2_steam:.6f} m³")
print(f"  v₂ = V₂/m = {v2_steam:.6f} m³/kg")

# Get saturation properties at P to check phase
sat_props_2 = st.get_saturation_properties(P=P)
vf_2 = sat_props_2['liquid']['v']
vg_2 = sat_props_2['vapor']['v']

print(f"  At P = {P} MPa: vf = {vf_2:.6f}, vg = {vg_2:.6f} m³/kg")

# Determine phase at state 2
if v2_steam < vf_2:
    print(f"  v₂ < vf → Compressed liquid (unlikely)")
    state2_steam = st.get_properties(P=P, T=T1_sat_C - 10)
    phase_2 = "Compressed Liquid"
    x2 = None
elif v2_steam > vg_2:
    print(f"  v₂ > vg → Superheated vapor")
    # Need to find T2 at P where v = v2_steam
    # For superheated: v increases with T at constant P
    # Use iteration
    T_min = T1_sat_C + 273.15
    T_max = T1_sat_C + 273.15 + 200  # Reasonable upper bound
    
    tolerance = 0.001
    max_iter = 50
    T2_guess = T_min + 50
    
    for iteration in range(max_iter):
        try:
            state_test = st.get_properties(P=P, T=T2_guess)
            v_test = state_test['v']
            error = abs((v_test - v2_steam) / v2_steam)
            
            if error < tolerance:
                break
            
            # Binary search
            if v_test > v2_steam:
                T_max = T2_guess
            else:
                T_min = T2_guess
            
            T2_guess = (T_min + T_max) / 2
        except:
            T_max = T2_guess
            T2_guess = (T_min + T_max) / 2
    
    state2_steam = st.get_properties(P=P, T=T2_guess)
    phase_2 = "Superheated Vapor"
    x2 = None
else:
    print(f"  vf < v₂ < vg → Two-phase mixture")
    # Calculate quality
    vfg_2 = vg_2 - vf_2
    x2 = (v2_steam - vf_2) / vfg_2
    print(f"  Quality x₂ = (v₂ - vf)/vfg = {x2:.4f}")
    
    state2_steam = st.get_properties(P=P, x=x2)
    phase_2 = f"Two-Phase (x={x2:.4f})"

T2_steam = state2_steam['T']
T2_steam_C = state2_steam['T_C']
v2_steam_actual = state2_steam['v']
u2_steam = state2_steam['u']
h2_steam = state2_steam['h']
s2_steam = state2_steam['s']

print(f"  T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K")
print(f"  v₂ = {v2_steam_actual:.6f} m³/kg")
if x2 is not None and 0 <= x2 <= 1:
    print(f"  Quality x₂ = {x2:.4f}")
print(f"  u₂ = {u2_steam:.2f} kJ/kg")
print(f"  h₂ = {h2_steam:.2f} kJ/kg")
print(f"  s₂ = {s2_steam:.4f} kJ/(kg·K)")
print(f"  Phase: {phase_2}")

# Calculate work and heat transfer
# For constant pressure: W = P(V₂ - V₁) = mP(v₂ - v₁)
W_steam = m * P * 1000 * (v2_steam_actual - v1_steam)  # Convert MPa·m³ to kJ
# For constant pressure: Q = m(h₂ - h₁)
Q_steam = m * (h2_steam - h1_steam)

print(f"\n{'Results for Steam:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K")
print(f"  Work Done:             W = {W_steam:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_steam:.2f} kJ")
print(f"  Change in entropy:     ΔS = {m*(s2_steam - s1_steam):.4f} kJ/K")

# ============================================================================
# SOLUTION B: AIR (Ideal Gas)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (b): FLUID IS AIR (Ideal Gas)")
print("="*80)

air = Air()

# State 1
state1_air = air.get_properties(P=P, T=T1)
v1_air = state1_air['v']
u1_air = state1_air['u']
h1_air = state1_air['h']
s1_air = state1_air['s']
cp_air = state1_air['cp']
R_air = state1_air['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_air:.6f} m³/kg")
print(f"  h₁ = {h1_air:.2f} kJ/kg")
print(f"  cp = {cp_air:.4f} kJ/(kg·K)")

V1_air = m * v1_air
print(f"  V₁ = m·v₁ = {V1_air:.6f} m³")

# State 2: For ideal gas at constant pressure, V₁/T₁ = V₂/T₂
# Since V₂ = 2V₁, then T₂ = 2T₁
T2_air = V_ratio * T1
T2_air_C = T2_air - 273.15

state2_air = air.get_properties(P=P, T=T2_air)
v2_air = state2_air['v']
u2_air = state2_air['u']
h2_air = state2_air['h']
s2_air = state2_air['s']

V2_air = m * v2_air

print(f"\nState 2 (Final):")
print(f"  P₂ = {P} MPa (constant pressure)")
print(f"  T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  v₂ = {v2_air:.6f} m³/kg")
print(f"  V₂ = {V2_air:.6f} m³")
print(f"  Verification: V₂/V₁ = {V2_air/V1_air:.6f} (should be 2.0)")
print(f"  Verification: T₂/T₁ = {T2_air/T1:.6f} (should be 2.0)")

# Calculate work and heat transfer
# W = ∫PdV = P(V₂ - V₁)
W_air = P * 1000 * (V2_air - V1_air)  # kJ
# Q = m·cp·ΔT for constant pressure
Q_air = m * cp_air * (T2_air - T1)
# Alternative: Q = m(h₂ - h₁)
Q_air_check = m * (h2_air - h1_air)

print(f"\n{'Results for Air:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  Work Done:             W = {W_air:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_air:.2f} kJ")
print(f"  Change in entropy:     ΔS = {m*(s2_air - s1_air):.4f} kJ/K")
print(f"\n  Verification using Q = m(h₂ - h₁):")
print(f"    Q = {Q_air_check:.2f} kJ ✓")
print(f"  Verification using W = mR(T₂ - T₁):")
print(f"    W = {m * R_air * (T2_air - T1):.2f} kJ ✓")

# ============================================================================
# SOLUTION C: METHANE (Ideal Gas)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (c): FLUID IS METHANE (Ideal Gas)")
print("="*80)

methane = Methane()

# State 1
state1_ch4 = methane.get_properties(P=P, T=T1)
v1_ch4 = state1_ch4['v']
u1_ch4 = state1_ch4['u']
h1_ch4 = state1_ch4['h']
s1_ch4 = state1_ch4['s']
cp_ch4 = state1_ch4['cp']
R_ch4 = state1_ch4['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_ch4:.6f} m³/kg")
print(f"  h₁ = {h1_ch4:.2f} kJ/kg")
print(f"  cp = {cp_ch4:.4f} kJ/(kg·K)")

V1_ch4 = m * v1_ch4
print(f"  V₁ = m·v₁ = {V1_ch4:.6f} m³")

# State 2: T₂ = 2T₁ for constant pressure when V doubles
T2_ch4 = V_ratio * T1
T2_ch4_C = T2_ch4 - 273.15

state2_ch4 = methane.get_properties(P=P, T=T2_ch4)
v2_ch4 = state2_ch4['v']
u2_ch4 = state2_ch4['u']
h2_ch4 = state2_ch4['h']
s2_ch4 = state2_ch4['s']

V2_ch4 = m * v2_ch4

print(f"\nState 2 (Final):")
print(f"  P₂ = {P} MPa (constant pressure)")
print(f"  T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  v₂ = {v2_ch4:.6f} m³/kg")
print(f"  V₂ = {V2_ch4:.6f} m³")
print(f"  Verification: V₂/V₁ = {V2_ch4/V1_ch4:.6f} (should be 2.0)")
print(f"  Verification: T₂/T₁ = {T2_ch4/T1:.6f} (should be 2.0)")

# Calculate work and heat transfer
W_ch4 = P * 1000 * (V2_ch4 - V1_ch4)  # kJ
Q_ch4 = m * cp_ch4 * (T2_ch4 - T1)
Q_ch4_check = m * (h2_ch4 - h1_ch4)

print(f"\n{'Results for Methane:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  Work Done:             W = {W_ch4:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_ch4:.2f} kJ")
print(f"  Change in entropy:     ΔS = {m*(s2_ch4 - s1_ch4):.4f} kJ/K")
print(f"\n  Verification using Q = m(h₂ - h₁):")
print(f"    Q = {Q_ch4_check:.2f} kJ ✓")
print(f"  Verification using W = mR(T₂ - T₁):")
print(f"    W = {m * R_ch4 * (T2_ch4 - T1):.2f} kJ ✓")

# ============================================================================
# COMPARISON OF RESULTS
# ============================================================================
print("\n" + "="*80)
print("COMPARISON OF ALL THREE FLUIDS")
print("="*80)

comparison_data = {
    'Fluid': ['Steam', 'Air', 'Methane'],
    'T₂ (°C)': [T2_steam_C, T2_air_C, T2_ch4_C],
    'T₂ (K)': [T2_steam, T2_air, T2_ch4],
    'Work W (kJ)': [W_steam, W_air, W_ch4],
    'Heat Q (kJ)': [Q_steam, Q_air, Q_ch4],
}

print(f"\n{'Property':<20} {'Steam':<20} {'Air':<20} {'Methane':<20}")
print("-"*80)
for key in ['T₂ (°C)', 'T₂ (K)', 'Work W (kJ)', 'Heat Q (kJ)']:
    values = comparison_data[key]
    print(f"{key:<20} {values[0]:<20.2f} {values[1]:<20.2f} {values[2]:<20.2f}")

print("\n" + "="*80)
print("✓ Problem 2 solution complete!")
print("="*80)

# ============================================================================
# VISUALIZATION: P-v and T-s Diagrams
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# P-v Diagram - Horizontal lines (constant pressure)
v_range_air = np.linspace(v1_air, v2_air, 50)
v_range_ch4 = np.linspace(v1_ch4, v2_ch4, 50)
v_range_steam = np.linspace(v1_steam, v2_steam_actual, 50)
P_const = np.ones(50) * P

ax1.plot(v_range_steam, P_const, 'b-', linewidth=2.5, label='Steam', marker='o', markevery=[0, -1], markersize=8)
ax1.plot(v_range_air, P_const, 'r-', linewidth=2.5, label='Air', marker='s', markevery=[0, -1], markersize=8)
ax1.plot(v_range_ch4, P_const, 'g-', linewidth=2.5, label='Methane', marker='^', markevery=[0, -1], markersize=8)
ax1.set_xlabel('Specific Volume, v (m³/kg)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Pressure, P (MPa)', fontsize=12, fontweight='bold')
ax1.set_title('P-v Diagram: Constant Pressure', fontsize=13, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)
ax1.set_xlim(left=0)

# T-s Diagram
s_range_steam = np.linspace(s1_steam, s2_steam, 50)
s_range_air = np.linspace(s1_air, s2_air, 50)
s_range_ch4 = np.linspace(s1_ch4, s2_ch4, 50)
T_range_steam = np.linspace(T1, T2_steam, 50)
T_range_air = np.linspace(T1, T2_air, 50)
T_range_ch4 = np.linspace(T1, T2_ch4, 50)

ax2.plot(s_range_steam, T_range_steam, 'b-', linewidth=2.5, label='Steam', marker='o', markevery=[0, -1], markersize=8)
ax2.plot(s_range_air, T_range_air, 'r-', linewidth=2.5, label='Air', marker='s', markevery=[0, -1], markersize=8)
ax2.plot(s_range_ch4, T_range_ch4, 'g-', linewidth=2.5, label='Methane', marker='^', markevery=[0, -1], markersize=8)
ax2.set_xlabel('Specific Entropy, s (kJ/(kg·K))', fontsize=12, fontweight='bold')
ax2.set_ylabel('Temperature, T (K)', fontsize=12, fontweight='bold')
ax2.set_title('T-s Diagram: Constant Pressure', fontsize=13, fontweight='bold')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3)

fig.suptitle('Problem 2: Constant Pressure Process (P = 0.7 MPa)', fontsize=15, fontweight='bold')
plt.tight_layout()
plt.savefig('problem2_diagrams.png', dpi=300, bbox_inches='tight')
print("\n✓ Saved diagram: problem2_diagrams.png")
plt.show()
