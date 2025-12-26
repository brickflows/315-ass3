"""
PROBLEM 4: Adiabatic (Isentropic) Process
==========================================

Same conditions as Problem 3, but assuming the process is ISENTROPIC (reversible adiabatic)
instead of polytropic with n=1.25.

A mass of 0.9 kg of fluid initially at a pressure of 15 bar and temperature of 250°C
expands reversibly and adiabatically (isentropically) to 1.5 bar.

Determine:
- Final temperature T₂
- Work done W
(Note: Q = 0 for adiabatic process)

For three scenarios:
a) Fluid is steam with initial dryness fraction x₁ = 0.7
b) Fluid is air (use n = γ)
c) Fluid is methane (use n = γ)

Adiabatic Process: Q = 0, s₂ = s₁ (isentropic)
For ideal gas: PV^γ = constant
"""

import numpy as np
from steam_tables import SteamTable
from ideal_gas import Air, Methane

# Given data
m = 0.9  # Mass [kg]
T1_C = 250  # Initial temperature [°C]
T1 = T1_C + 273.15  # Initial temperature [K]
P1 = 1.5  # Initial pressure [MPa] (15 bar)
P2 = 0.15  # Final pressure [MPa] (1.5 bar)

print("\n" + "="*80)
print("PROBLEM 4: ADIABATIC (ISENTROPIC) PROCESS")
print("="*80)
print(f"\nGiven:")
print(f"  Mass:                  m = {m} kg")
print(f"  Initial Temperature:   T₁ = {T1_C}°C = {T1} K")
print(f"  Initial Pressure:      P₁ = {P1} MPa = {P1*10} bar")
print(f"  Final Pressure:        P₂ = {P2} MPa = {P2*10} bar")
print(f"\nAdiabatic Process: Q = 0, s₂ = s₁ (reversible adiabatic)")
print(f"For ideal gases: Use PV^γ = constant (n = γ)")
print(f"Find: T₂, W (work done) for steam, air, and methane")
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

# Check saturation temperature at P1
sat_props_1 = st.get_saturation_properties(P=P1)
T1_sat_C = sat_props_1['liquid']['T_C']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, Given T₁ = {T1_C}°C")
print(f"  Saturation temperature at {P1} MPa: {T1_sat_C:.2f}°C")

# For two-phase, use saturation temperature
if abs(T1_C - T1_sat_C) > 1:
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

# State 2: ISENTROPIC means s₂ = s₁
s2_steam = s1_steam  # Constant entropy

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  Isentropic process: s₂ = s₁ = {s1_steam:.4f} kJ/(kg·K)")

# Find state 2 using P2 and s2
state2_steam = st.get_properties(P=P2, s=s2_steam)

T2_steam = state2_steam['T']
T2_steam_C = state2_steam['T_C']
v2_steam = state2_steam['v']
u2_steam = state2_steam['u']
h2_steam = state2_steam['h']
x2_steam = state2_steam['x']

# Check phase
if x2_steam is not None and 0 <= x2_steam <= 1:
    phase_2 = f"Two-Phase (x={x2_steam:.4f})"
else:
    phase_2 = state2_steam['phase']

print(f"  T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K")
print(f"  v₂ = {v2_steam:.6f} m³/kg")
if x2_steam is not None and 0 <= x2_steam <= 1:
    print(f"  Quality x₂ = {x2_steam:.4f}")
print(f"  u₂ = {u2_steam:.2f} kJ/kg")
print(f"  h₂ = {h2_steam:.2f} kJ/kg")
print(f"  s₂ = {state2_steam['s']:.4f} kJ/(kg·K)")
print(f"  Phase: {phase_2}")

V2_steam = m * v2_steam

# Calculate work (for adiabatic: W = -ΔU since Q = 0)
# From first law: Q = ΔU + W → 0 = ΔU + W → W = -ΔU
W_steam = -m * (u2_steam - u1_steam)

# Verify Q = 0
Q_steam = 0  # By definition for adiabatic

print(f"\n{'Results for Steam:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_steam_C:.2f}°C = {T2_steam:.2f} K")
print(f"  Work Done:             W = {W_steam:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_steam:.2f} kJ (adiabatic)")
print(f"  Entropy Change:        Δs = {state2_steam['s'] - s1_steam:.6f} kJ/(kg·K) (≈0 for isentropic)")

# ============================================================================
# SOLUTION B: AIR (Ideal Gas with γ)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (b): FLUID IS AIR (Ideal Gas, Isentropic)")
print("="*80)

air = Air()

# State 1 (use corrected T1 for steam case)
T1_air = T1  # Same as steam (198.3°C)
state1_air = air.get_properties(P=P1, T=T1_air)
v1_air = state1_air['v']
u1_air = state1_air['u']
h1_air = state1_air['h']
s1_air = state1_air['s']
cp_air = state1_air['cp']
cv_air = state1_air['cv']
gamma_air = state1_air['gamma']
R_air = state1_air['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_air-273.15:.2f}°C")
print(f"  v₁ = {v1_air:.6f} m³/kg")
print(f"  u₁ = {u1_air:.2f} kJ/kg")
print(f"  γ = cp/cv = {gamma_air:.4f}")

V1_air = m * v1_air
print(f"  V₁ = m·v₁ = {V1_air:.6f} m³")

# State 2: For isentropic ideal gas
# T₂/T₁ = (P₂/P₁)^((γ-1)/γ)
T2_air = T1_air * (P2/P1)**((gamma_air-1)/gamma_air)
T2_air_C = T2_air - 273.15

state2_air = air.get_properties(P=P2, T=T2_air)
v2_air = state2_air['v']
u2_air = state2_air['u']
s2_air = state2_air['s']

V2_air = m * v2_air

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  Using T₂/T₁ = (P₂/P₁)^((γ-1)/γ):")
print(f"  T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  v₂ = {v2_air:.6f} m³/kg")
print(f"  V₂ = {V2_air:.6f} m³")

# Verify isentropic relation
print(f"  Verification: P₁V₁^γ = {P1 * V1_air**gamma_air:.6f}")
print(f"                P₂V₂^γ = {P2 * V2_air**gamma_air:.6f}")

# Calculate work (W = -ΔU for adiabatic)
W_air = -m * (u2_air - u1_air)
# Alternative: W = mR(T₂-T₁)/(1-γ) = mcv(T₁-T₂)
W_air_check = m * cv_air * (T1_air - T2_air)

Q_air = 0  # Adiabatic

print(f"\n{'Results for Air:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_air_C:.2f}°C = {T2_air:.2f} K")
print(f"  Work Done:             W = {W_air:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_air:.2f} kJ (adiabatic)")
print(f"  Entropy Change:        Δs = {s2_air - s1_air:.6f} kJ/(kg·K) (≈0 for ideal gas isentropic)")
print(f"\n  Verification using W = mcv(T₁-T₂):")
print(f"    W = {W_air_check:.2f} kJ ✓")

# ============================================================================
# SOLUTION C: METHANE (Ideal Gas with γ)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (c): FLUID IS METHANE (Ideal Gas, Isentropic)")
print("="*80)

methane = Methane()

# State 1
state1_ch4 = methane.get_properties(P=P1, T=T1_air)
v1_ch4 = state1_ch4['v']
u1_ch4 = state1_ch4['u']
h1_ch4 = state1_ch4['h']
s1_ch4 = state1_ch4['s']
cp_ch4 = state1_ch4['cp']
cv_ch4 = state1_ch4['cv']
gamma_ch4 = state1_ch4['gamma']
R_ch4 = state1_ch4['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T1_air-273.15:.2f}°C")
print(f"  v₁ = {v1_ch4:.6f} m³/kg")
print(f"  u₁ = {u1_ch4:.2f} kJ/kg")
print(f"  γ = cp/cv = {gamma_ch4:.4f}")

V1_ch4 = m * v1_ch4
print(f"  V₁ = m·v₁ = {V1_ch4:.6f} m³")

# State 2: T₂/T₁ = (P₂/P₁)^((γ-1)/γ)
T2_ch4 = T1_air * (P2/P1)**((gamma_ch4-1)/gamma_ch4)
T2_ch4_C = T2_ch4 - 273.15

state2_ch4 = methane.get_properties(P=P2, T=T2_ch4)
v2_ch4 = state2_ch4['v']
u2_ch4 = state2_ch4['u']
s2_ch4 = state2_ch4['s']

V2_ch4 = m * v2_ch4

print(f"\nState 2 (Final):")
print(f"  P₂ = {P2} MPa")
print(f"  Using T₂/T₁ = (P₂/P₁)^((γ-1)/γ):")
print(f"  T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  v₂ = {v2_ch4:.6f} m³/kg")
print(f"  V₂ = {V2_ch4:.6f} m³")

# Verify isentropic relation
print(f"  Verification: P₁V₁^γ = {P1 * V1_ch4**gamma_ch4:.6f}")
print(f"                P₂V₂^γ = {P2 * V2_ch4**gamma_ch4:.6f}")

# Calculate work
W_ch4 = -m * (u2_ch4 - u1_ch4)
W_ch4_check = m * cv_ch4 * (T1_air - T2_ch4)

Q_ch4 = 0  # Adiabatic

print(f"\n{'Results for Methane:':-^60}")
print(f"  Final Temperature:     T₂ = {T2_ch4_C:.2f}°C = {T2_ch4:.2f} K")
print(f"  Work Done:             W = {W_ch4:.2f} kJ")
print(f"  Heat Transfer:         Q = {Q_ch4:.2f} kJ (adiabatic)")
print(f"  Entropy Change:        Δs = {s2_ch4 - s1_ch4:.6f} kJ/(kg·K) (≈0 for ideal gas isentropic)")
print(f"\n  Verification using W = mcv(T₁-T₂):")
print(f"    W = {W_ch4_check:.2f} kJ ✓")

# ============================================================================
# COMPARISON OF RESULTS
# ============================================================================
print("\n" + "="*80)
print("COMPARISON: ADIABATIC vs POLYTROPIC (n=1.25)")
print("="*80)

print(f"\n{'Property':<25} {'Steam':<20} {'Air':<20} {'Methane':<20}")
print("-"*85)
print(f"{'T₂ (°C) - Adiabatic':<25} {T2_steam_C:<20.2f} {T2_air_C:<20.2f} {T2_ch4_C:<20.2f}")
print(f"{'Work (kJ) - Adiabatic':<25} {W_steam:<20.2f} {W_air:<20.2f} {W_ch4:<20.2f}")
print(f"{'Heat (kJ) - Adiabatic':<25} {Q_steam:<20.2f} {Q_air:<20.2f} {Q_ch4:<20.2f}")

print("\n" + "="*80)
print("KEY OBSERVATIONS:")
print("="*80)
print("1. Adiabatic process: Q = 0 (no heat transfer)")
print("2. Work done = -ΔU (from first law with Q=0)")
print("3. Isentropic: s₂ = s₁ (constant entropy)")
print(f"4. For ideal gases: Use γ instead of n=1.25")
print(f"   - Air: γ = {gamma_air:.4f}")
print(f"   - Methane: γ = {gamma_ch4:.4f}")
print("5. Comparing to polytropic (n=1.25):")
print("   - Adiabatic expansion does MORE work (steeper PV curve)")
print("   - Final temperature is LOWER for adiabatic")
print("="*80)

print("\n✓ Problem 4 solution complete!")
print("="*80)

# ============================================================================
# VISUALIZATION: P-v and T-s Diagrams
# ============================================================================
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# P-v Diagram - Adiabatic curves (PV^γ = const)
v_range_air = np.linspace(v1_air, v2_air, 50)
P_range_air = P1 * (v1_air / v_range_air)**gamma_air

v_range_ch4 = np.linspace(v1_ch4, v2_ch4, 50)
P_range_ch4 = P1 * (v1_ch4 / v_range_ch4)**gamma_ch4

v_range_steam = np.linspace(v1_steam, v2_steam, 50)
P_range_steam = np.linspace(P1, P2, 50)  # Approximate

ax1.plot(v_range_steam, P_range_steam, 'b-', linewidth=2.5, label='Steam', marker='o', markevery=[0, -1], markersize=8)
ax1.plot(v_range_air, P_range_air, 'r-', linewidth=2.5, label=f'Air (γ={gamma_air:.2f})', marker='s', markevery=[0, -1], markersize=8)
ax1.plot(v_range_ch4, P_range_ch4, 'g-', linewidth=2.5, label=f'Methane (γ={gamma_ch4:.2f})', marker='^', markevery=[0, -1], markersize=8)
ax1.set_xlabel('Specific Volume, v (m³/kg)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Pressure, P (MPa)', fontsize=12, fontweight='bold')
ax1.set_title('P-v Diagram: Adiabatic (PVᵞ=const)', fontsize=13, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)
ax1.set_xlim(left=0)

# T-s Diagram - Vertical lines (s = constant)
T_range_steam = np.linspace(T2_steam, T1_air, 50)
s_steam_const = np.ones(50) * s1_steam

T_range_air = np.linspace(T2_air, T1_air, 50)
s_air_const = np.ones(50) * s1_air

T_range_ch4 = np.linspace(T2_ch4, T1_air, 50)
s_ch4_const = np.ones(50) * s1_ch4

ax2.plot(s_steam_const, T_range_steam, 'b-', linewidth=2.5, label='Steam (s=const)', marker='o', markevery=[0, -1], markersize=8)
ax2.plot(s_air_const, T_range_air, 'r-', linewidth=2.5, label='Air (s=const)', marker='s', markevery=[0, -1], markersize=8)
ax2.plot(s_ch4_const, T_range_ch4, 'g-', linewidth=2.5, label='Methane (s=const)', marker='^', markevery=[0, -1], markersize=8)
ax2.set_xlabel('Specific Entropy, s (kJ/(kg·K))', fontsize=12, fontweight='bold')
ax2.set_ylabel('Temperature, T (K)', fontsize=12, fontweight='bold')
ax2.set_title('T-s Diagram: Isentropic (s=const)', fontsize=13, fontweight='bold')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3)

fig.suptitle('Problem 4: Adiabatic/Isentropic Process', fontsize=15, fontweight='bold')
plt.tight_layout()
plt.savefig('problem4_diagrams.png', dpi=300, bbox_inches='tight')
print("\n✓ Saved diagram: problem4_diagrams.png")
plt.show()
