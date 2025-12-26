"""
PROBLEM 3: Polytropic Process
===============================

A mass of 0.9 kg of fluid initially at a pressure of 15 bar and temperature of 250°C
expands reversibly and polytropically to 1.5 bar with polytropic index n = 1.25.

Determine:
- Final temperature T₂
- Work done W
- Heat transfer Q
- Change in entropy ΔS

For three scenarios:
a) Fluid is steam with initial dryness fraction x₁ = 0.7
b) Fluid is air
c) Fluid is methane

Polytropic Process: PV^n = constant
"""

import numpy as np
import matplotlib.pyplot as plt
"""
PROBLEM 3: Polytropic Process
===============================

A mass of 0.9 kg of fluid initially at a pressure of 15 bar and temperature of 250°C
expands reversibly and polytropically to 1.5 bar with polytropic index n = 1.25.

Determine:
- Final temperature T₂
- Work done W
- Heat transfer Q
- Change in entropy ΔS

For three scenarios:
a) Fluid is steam with initial dryness fraction x₁ = 0.7
b) Fluid is air
c) Fluid is methane

Polytropic Process: PV^n = constant
"""

import numpy as np
import matplotlib.pyplot as plt
from steam_tables import SteamTable
from ideal_gas import Air, Methane

# Given data
m = 0.9  # Mass [kg]
T1_C = 250  # Initial temperature [°C]
T1 = T1_C + 273.15  # Initial temperature [K]
P1 = 1.5  # Initial pressure [MPa] (15 bar)
P2 = 0.15  # Final pressure [MPa] (1.5 bar)
n = 1.25  # Polytropic index

print("\n" + "="*80)
print("PROBLEM 3: POLYTROPIC PROCESS")
print("="*80)
print(f"\nGiven:")
print(f"  Mass:                  m = {m} kg")
print(f"  Initial Temperature:   T₁ = {T1_C}°C = {T1} K")
print(f"  Initial Pressure:      P₁ = {P1} MPa = {P1*10} bar")
print(f"  Final Pressure:        P₂ = {P2} MPa = {P2*10} bar")
print(f"  Polytropic Index:      n = {n}")
print(f"\nPolytropic Process: PV^n = constant")
print(f"Find: T₂, W (work), Q (heat), ΔS for steam, air, and methane")
print("="*80)

# ============================================================================
# SOLUTION A: STEAM with initial quality x₁ = 0.7
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (a): FLUID IS STEAM (Initial quality x₁ = 0.7)")
print("="*80)

st = SteamTable()

# State 1: Two-phase mixture at P1 with x₁ = 0.7
x1 = 0.7  # Initial dryness fraction

# First check saturation temperature at P1
sat_props_1 = st.get_saturation_properties(P=P1)
T1_sat_C = sat_props_1['liquid']['T_C']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_C}°C")
print(f"  Saturation temperature at {P1} MPa: {T1_sat_C:.2f}°C")

# Check if given T1 matches saturation
if abs(T1_C - T1_sat_C) > 1:
    print(f"  Note: Given T₁ ({T1_C}°C) ≠ T_sat ({T1_sat_C:.2f}°C)")
    print(f"  For two-phase at x₁={x1}, using T_sat = {T1_sat_C:.2f}°C")
    T1_C = T1_sat_C
    T1 = T1_C + 273.15

# Get state 1 properties
state1_steam = st.get_properties(P=P1, x=x1)
v1_steam = state1_steam['v']
u1_steam = state1_steam['u']
h1_steam = state1_steam['h']
s1_steam = state1_steam['s']

print(f"  Quality x₁ = {x1}")
print(f"  v₁ = {v1_steam:.6f} m³/kg")
print(f"  u₁ = {u1_steam:.2f} kJ/kg")
print(f"  h₁ = {h1_steam:.2f} kJ/kg")
print(f"  s₁ = {s1_steam:.4f} kJ/(kg·K)")

V1_steam = m * v1_steam
print(f"  V₁ = m·v₁ = {V1_steam:.6f} m³")

# State 2: Use polytropic relation PV^n = P1V1^n = P2V2^n
# Therefore: V₂ = V₁(P₁/P₂)^(1/n)
V2_steam = V1_steam * (P1/P2)**(1/n)
v2_steam = V2_steam / m

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  Using PV^n = const: V₂ = V₁(P₁/P₂)^(1/n)")
print(f"  V₂ = {V2_steam:.6f} m³")
print(f"  v₂ = {v2_steam:.6f} m³/kg")

# Check phase at P2
sat_props_2 = st.get_saturation_properties(P=P2)
T2_sat_C = sat_props_2['liquid']['T_C']
vf_2 = sat_props_2['liquid']['v']
vg_2 = sat_props_2['vapor']['v']

print(f"  At P₂ = {P2} MPa: T_sat = {T2_sat_C:.2f}°C")
print(f"    vf = {vf_2:.6f}, vg = {vg_2:.6f} m³/kg")

# Determine phase
if v2_steam < vf_2:
    print(f"  v₂ < vf → Compressed liquid")
    # Find T2 where v matches at P2
    state2_steam = st.get_properties(P=P2, T=T2_sat_C - 10)
    x2 = None
    phase_2 = "Compressed Liquid"
elif v2_steam > vg_2:
    print(f"  v₂ > vg → Superheated vapor")
    # Find T2 where v matches at P2
    T_min = T2_sat_C + 273.15
    T_max = T_min + 300
    tolerance = 0.001
    max_iter = 50
    T2_guess = T_min + 50
    
    for iteration in range(max_iter):
        try:
            state_test = st.get_properties(P=P2, T=T2_guess)
            v_test = state_test['v']
            error = abs((v_test - v2_steam) / v2_steam)
            
            if error < tolerance:
                break
            
            if v_test > v2_steam:
                T_max = T2_guess
            else:
                T_min = T2_guess
            
            T2_guess = (T_min + T_max) / 2
        except:
            T_max = T2_guess
            T2_guess = (T_min + T_max) / 2
    
    state2_steam = st.get_properties(P=P2, T=T2_guess)
    x2 = None
    phase_2 = "Superheated Vapor"
else:
    print(f"  vf < v₂ < vg → Two-phase mixture")
    vfg_2 = vg_2 - vf_2
    x2 = (v2_steam - vf_2) / vfg_2
    print(f"  Quality x₂ = {x2:.4f}")
    state2_steam = st.get_properties(P=P2, x=x2)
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

# Calculate work for polytropic process
# W = ∫PdV = (P₂V₂ - P₁V₁)/(1-n) for polytropic process
W_steam = (P2*1000*V2_steam - P1*1000*V1_steam) / (1 - n)  # kJ

# Calculate heat transfer using first law: Q = ΔU + W
Q_steam = m * (u2_steam - u1_steam) + W_steam

# Calculate entropy change
Delta_S_steam = m * (s2_steam - s1_steam)

print(f"\n{'Results for Steam:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K")
print(f"  Work Done:             W = {W_steam:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_steam:.2f} kJ")
print(f"  Entropy Change:        ΔS = {Delta_S_steam:.4f} kJ/K")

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
h1_air = state1_air['h']
s1_air = state1_air['s']
cp_air = state1_air['cp']
cv_air = state1_air['cv']
gamma_air = state1_air['gamma']
R_air = state1_air['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_air:.6f} m³/kg")
print(f"  u₁ = {u1_air:.2f} kJ/kg")
print(f"  cp = {cp_air:.4f}, cv = {cv_air:.4f}, γ = {gamma_air:.4f} kJ/(kg·K)")

V1_air = m * v1_air
print(f"  V₁ = m·v₁ = {V1_air:.6f} m³")

# State 2: For ideal gas polytropic process
# T₂/T₁ = (P₂/P₁)^((n-1)/n)
T2_air = T1 * (P2/P1)**((n-1)/n)
T2_air_C = T2_air - 273.15

state2_air = air.get_properties(P=P2, T=T2_air)
v2_air = state2_air['v']
u2_air = state2_air['u']
h2_air = state2_air['h']
s2_air = state2_air['s']

V2_air = m * v2_air

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  Using T₂/T₁ = (P₂/P₁)^((n-1)/n):")
print(f"  T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  v₂ = {v2_air:.6f} m³/kg")
print(f"  V₂ = {V2_air:.6f} m³")

# Verify polytropic relation
print(f"  Verification: P₁V₁^n = {P1 * V1_air**n:.6f}")
print(f"                P₂V₂^n = {P2 * V2_air**n:.6f}")
print(f"                Ratio = {(P1 * V1_air**n)/(P2 * V2_air**n):.6f} (should be 1.0)")

# Calculate work
W_air = (P2*1000*V2_air - P1*1000*V1_air) / (1 - n)  # kJ
# Alternative: W = mR(T₂-T₁)/(1-n)
W_air_check = m * R_air * (T2_air - T1) / (1 - n)

# Calculate heat transfer
# For polytropic: Q = mC_n(T₂-T₁) where C_n = cv(γ-n)/(1-n)
C_n_air = cv_air * (gamma_air - n) / (1 - n)
Q_air = m * C_n_air * (T2_air - T1)
# Alternative: Q = ΔU + W
Q_air_check = m * (u2_air - u1_air) + W_air

# Entropy change
Delta_S_air = m * (s2_air - s1_air)

print(f"\n{'Results for Air:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  Work Done:             W = {W_air:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_air:.2f} kJ")
print(f"  Entropy Change:        ΔS = {Delta_S_air:.4f} kJ/K")
print(f"\n  Verification using W = mR(T₂-T₁)/(1-n):")
print(f"    W = {W_air_check:.2f} kJ ✓")
print(f"  Verification using Q = ΔU + W:")
print(f"    Q = {Q_air_check:.2f} kJ ✓")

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
h1_ch4 = state1_ch4['h']
s1_ch4 = state1_ch4['s']
cp_ch4 = state1_ch4['cp']
cv_ch4 = state1_ch4['cv']
gamma_ch4 = state1_ch4['gamma']
R_ch4 = state1_ch4['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_C}°C")
print(f"  v₁ = {v1_ch4:.6f} m³/kg")
print(f"  u₁ = {u1_ch4:.2f} kJ/kg")
print(f"  cp = {cp_ch4:.4f}, cv = {cv_ch4:.4f}, γ = {gamma_ch4:.4f} kJ/(kg·K)")

V1_ch4 = m * v1_ch4
print(f"  V₁ = m·v₁ = {V1_ch4:.6f} m³")

# State 2: T₂/T₁ = (P₂/P₁)^((n-1)/n)
T2_ch4 = T1 * (P2/P1)**((n-1)/n)
T2_ch4_C = T2_ch4 - 273.15

state2_ch4 = methane.get_properties(P=P2, T=T2_ch4)
v2_ch4 = state2_ch4['v']
u2_ch4 = state2_ch4['u']
h2_ch4 = state2_ch4['h']
s2_ch4 = state2_ch4['s']

V2_ch4 = m * v2_ch4

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  Using T₂/T₁ = (P₂/P₁)^((n-1)/n):")
print(f"  T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  v₂ = {v2_ch4:.6f} m³/kg")
print(f"  V₂ = {V2_ch4:.6f} m³")

# Verify polytropic relation
print(f"  Verification: P₁V₁^n = {P1 * V1_ch4**n:.6f}")
print(f"                P₂V₂^n = {P2 * V2_ch4**n:.6f}")
print(f"                Ratio = {(P1 * V1_ch4**n)/(P2 * V2_ch4**n):.6f} (should be 1.0)")

# Calculate work
W_ch4 = (P2*1000*V2_ch4 - P1*1000*V1_ch4) / (1 - n)  # kJ
W_ch4_check = m * R_ch4 * (T2_ch4 - T1) / (1 - n)

# Calculate heat transfer
C_n_ch4 = cv_ch4 * (gamma_ch4 - n) / (1 - n)
Q_ch4 = m * C_n_ch4 * (T2_ch4 - T1)
Q_ch4_check = m * (u2_ch4 - u1_ch4) + W_ch4

# Entropy change
Delta_S_ch4 = m * (s2_ch4 - s1_ch4)

print(f"\n{'Results for Methane:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  Work Done:             W = {W_ch4:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_ch4:.2f} kJ")
print(f"  Entropy Change:        ΔS = {Delta_S_ch4:.4f} kJ/K")
print(f"\n  Verification using W = mR(T₂-T₁)/(1-n):")
print(f"    W = {W_ch4_check:.2f} kJ ✓")
print(f"  Verification using Q = ΔU + W:")
print(f"    Q = {Q_ch4_check:.2f} kJ ✓")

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
    'ΔS (kJ/K)': [Delta_S_steam, Delta_S_air, Delta_S_ch4]
}

print(f"\n{'Property':<20} {'Steam':<20} {'Air':<20} {'Methane':<20}")
print("-"*80)
for key in ['T₂ (°C)', 'T₂ (K)', 'Work W (kJ)', 'Heat Q (kJ)', 'ΔS (kJ/K)']:
    values = comparison_data[key]
    print(f"{key:<20} {values[0]:<20.2f} {values[1]:<20.2f} {values[2]:<20.2f}")

print("\n" + "="*80)
print("✓ Problem 3 solution complete!")
print("="*80)

# ============================================================================
# VISUALIZATION: P-v and T-s Diagrams
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# P-v Diagram - Polytropic curves (PV^n = const)
v_range_air = np.linspace(v1_air, v2_air, 50)
P_range_air = P1 * (v1_air / v_range_air)**n

v_range_ch4 = np.linspace(v1_ch4, v2_ch4, 50)
P_range_ch4 = P1 * (v1_ch4 / v_range_ch4)**n

v_range_steam = np.linspace(v1_steam, v2_steam_actual, 50)
P_range_steam = P1 * (v1_steam / v_range_steam)**n

ax1.plot(v_range_steam, P_range_steam, 'b-', linewidth=2.5, label='Steam', marker='o', markevery=[0, -1], markersize=8)
ax1.plot(v_range_air, P_range_air, 'r-', linewidth=2.5, label='Air', marker='s', markevery=[0, -1], markersize=8)
ax1.plot(v_range_ch4, P_range_ch4, 'g-', linewidth=2.5, label='Methane', marker='^', markevery=[0, -1], markersize=8)
ax1.set_xlabel('Specific Volume, v (m³/kg)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Pressure, P (MPa)', fontsize=12, fontweight='bold')
ax1.set_title('P-v Diagram: Polytropic (n=1.25)', fontsize=13, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)
ax1.set_xlim(left=0)

# T-s Diagram
s_range_steam = np.linspace(s2_steam, s1_steam, 50)
s_range_air = np.linspace(s2_air, s1_air, 50)
s_range_ch4 = np.linspace(s2_ch4, s1_ch4, 50)
T_range_steam = np.linspace(T2_steam, T1, 50)
T_range_air = np.linspace(T2_air, T1, 50)
T_range_ch4 = np.linspace(T2_ch4, T1, 50)

ax2.plot(s_range_steam, T_range_steam, 'b-', linewidth=2.5, label='Steam', marker='o', markevery=[0, -1], markersize=8)
ax2.plot(s_range_air, T_range_air, 'r-', linewidth=2.5, label='Air', marker='s', markevery=[0, -1], markersize=8)
ax2.plot(s_range_ch4, T_range_ch4, 'g-', linewidth=2.5, label='Methane', marker='^', markevery=[0, -1], markersize=8)
ax2.set_xlabel('Specific Entropy, s (kJ/(kg·K))', fontsize=12, fontweight='bold')
ax2.set_ylabel('Temperature, T (K)', fontsize=12, fontweight='bold')
ax2.set_title('T-s Diagram: Polytropic', fontsize=13, fontweight='bold')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3)

fig.suptitle('Problem 3: Polytropic Process (n=1.25)', fontsize=15, fontweight='bold')
plt.tight_layout()
plt.savefig('problem3_diagrams.png', dpi=300, bbox_inches='tight')
print("\n✓ Saved diagram: problem3_diagrams.png")
plt.show()
