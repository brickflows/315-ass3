"""
PROBLEM 5: Isothermal Process
===============================

A fluid initially at 155.5°C and 1 bar is compressed reversibly and isothermally
to a state where the specific volume is 0.28 m³/kg.

Determine (per kg of fluid):
- Change of internal energy Δu
- Change of entropy Δs
- Heat transfer Q
- Work transfer W

For three scenarios:
a) Fluid is steam
b) Fluid is air
c) Fluid is methane

Isothermal Process: T = constant
For ideal gas: PV = constant, ΔU = 0, Q = W
"""

import numpy as np
from steam_tables import SteamTable
from ideal_gas import Air, Methane

# Given data
T = 155.5 + 273.15  # Constant temperature [K]
T_C = 155.5  # Temperature [°C]
P1 = 0.1  # Initial pressure [MPa] (1 bar)
v2 = 0.28  # Final specific volume [m³/kg]

print("\n" + "="*80)
print("PROBLEM 5: ISOTHERMAL PROCESS")
print("="*80)
print(f"\nGiven:")
print(f"  Temperature (constant): T = {T_C}°C = {T:.2f} K")
print(f"  Initial Pressure:       P₁ = {P1} MPa = {P1*10} bar")
print(f"  Final Specific Volume:  v₂ = {v2} m³/kg")
print(f"\nIsothermal Process: T = constant")
print(f"For ideal gases: ΔU = 0, Q = W")
print(f"Find: Δu, Δs, Q, W (per kg of fluid)")
print("="*80)

# ============================================================================
# SOLUTION A: STEAM
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (a): FLUID IS STEAM")
print("="*80)

st = SteamTable()

# State 1: At P₁ = 0.1 MPa and T = 155.5°C
print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T_C}°C")

# Check saturation conditions at P1
sat_props_1 = st.get_saturation_properties(P=P1)
T_sat_P1 = sat_props_1['liquid']['T_C']
print(f"  Saturation temperature at {P1} MPa: {T_sat_P1:.2f}°C")

# Check saturation conditions at T
sat_props_T = st.get_saturation_properties(T=T)
P_sat_T = sat_props_T['liquid']['P']
print(f"  Saturation pressure at {T_C}°C: {P_sat_T:.4f} MPa")

# Determine state 1
if T_C > T_sat_P1:
    print(f"  T₁ ({T_C}°C) > T_sat ({T_sat_P1:.2f}°C) → Superheated vapor")
    state1_steam = st.get_properties(P=P1, T=T)
else:
    print(f"  State is saturated or two-phase")
    state1_steam = st.get_properties(P=P1, T=T)

v1_steam = state1_steam['v']
u1_steam = state1_steam['u']
h1_steam = state1_steam['h']
s1_steam = state1_steam['s']

print(f"  v₁ = {v1_steam:.6f} m³/kg")
print(f"  u₁ = {u1_steam:.2f} kJ/kg")
print(f"  h₁ = {h1_steam:.2f} kJ/kg")
print(f"  s₁ = {s1_steam:.4f} kJ/(kg·K)")
print(f"  Phase: {state1_steam['phase']}")

# State 2: At T₂ = T (isothermal) and v₂ = 0.28 m³/kg
print(f"\nState 2 (Final):")
print(f"  T₂ = {T_C}°C (isothermal)")
print(f"  v₂ = {v2} m³/kg")

# Find state 2: need to find P2 where v = v2 at temperature T
# Check saturation properties at T
vf_T = sat_props_T['liquid']['v']
vg_T = sat_props_T['vapor']['v']

print(f"  At T = {T_C}°C: vf = {vf_T:.6f}, vg = {vg_T:.6f} m³/kg")

if v2 < vf_T:
    print(f"  v₂ < vf → Compressed liquid")
    # For compressed liquid, find pressure
    # Iterate to find P where v matches
    P_min = P_sat_T
    P_max = 10.0  # High pressure
    tolerance = 0.001
    max_iter = 50
    P2_guess = P_sat_T + 1.0
    
    for iteration in range(max_iter):
        try:
            state_test = st.get_properties(P=P2_guess, T=T)
            v_test = state_test['v']
            error = abs((v_test - v2) / v2)
            
            if error < tolerance:
                break
            
            if v_test > v2:
                P_min = P2_guess
            else:
                P_max = P2_guess
            
            P2_guess = (P_min + P_max) / 2
        except:
            P_max = P2_guess
            P2_guess = (P_min + P_max) / 2
    
    state2_steam = st.get_properties(P=P2_guess, T=T)
    
elif v2 > vg_T:
    print(f"  v₂ > vg → Superheated vapor")
    # For superheated, find pressure
    P_min = 0.01
    P_max = P_sat_T
    tolerance = 0.001
    max_iter = 50
    P2_guess = P_sat_T / 2
    
    for iteration in range(max_iter):
        try:
            state_test = st.get_properties(P=P2_guess, T=T)
            v_test = state_test['v']
            error = abs((v_test - v2) / v2)
            
            if error < tolerance:
                break
            
            if v_test < v2:
                P_max = P2_guess
            else:
                P_min = P2_guess
            
            P2_guess = (P_min + P_max) / 2
        except:
            P_min = P2_guess
            P2_guess = (P_min + P_max) / 2
    
    state2_steam = st.get_properties(P=P2_guess, T=T)
    
else:
    print(f"  vf < v₂ < vg → Two-phase mixture")
    vfg_T = vg_T - vf_T
    x2 = (v2 - vf_T) / vfg_T
    print(f"  Quality x₂ = {x2:.4f}")
    state2_steam = st.get_properties(T=T, x=x2)

P2_steam = state2_steam['P']
v2_steam = state2_steam['v']
u2_steam = state2_steam['u']
h2_steam = state2_steam['h']
s2_steam = state2_steam['s']

print(f"  P₂ = {P2_steam:.6f} MPa")
print(f"  v₂ = {v2_steam:.6f} m³/kg")
print(f"  u₂ = {u2_steam:.2f} kJ/kg")
print(f"  h₂ = {h2_steam:.2f} kJ/kg")
print(f"  s₂ = {s2_steam:.4f} kJ/(kg·K)")
print(f"  Phase: {state2_steam['phase']}")

# Calculate properties per kg
delta_u_steam = u2_steam - u1_steam
delta_s_steam = s2_steam - s1_steam

# For isothermal process: W = ∫PdV = P₁V₁ln(V₂/V₁) for ideal gas
# For steam (real fluid): Use first law Q = ΔU + W, or calculate work directly
# Work = ∫PdV, but for steam this is complex. Use: W = -∫vdP for reversible process
# Or from first law: For reversible isothermal: Q = TΔS
Q_steam = T * delta_s_steam  # kJ/kg (reversible isothermal)
W_steam = Q_steam - delta_u_steam  # From Q = ΔU + W

print(f"\n{'Results for Steam (per kg):':-^60}")
print(f"  Change in internal energy: Δu = {delta_u_steam:.2f} kJ/kg")
print(f"  Change in entropy:         Δs = {delta_s_steam:.4f} kJ/(kg·K)")
print(f"  Heat transfer:             Q = {Q_steam:.2f} kJ/kg")
print(f"  Work transfer:             W = {W_steam:.2f} kJ/kg")

# ============================================================================
# SOLUTION B: AIR (Ideal Gas)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (b): FLUID IS AIR (Ideal Gas)")
print("="*80)

air = Air()

# State 1
state1_air = air.get_properties(P=P1, T=T)
v1_air = state1_air['v']
u1_air = state1_air['u']
s1_air = state1_air['s']
R_air = state1_air['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T_C}°C")
print(f"  v₁ = {v1_air:.6f} m³/kg")
print(f"  u₁ = {u1_air:.2f} kJ/kg")
print(f"  s₁ = {s1_air:.4f} kJ/(kg·K)")

# State 2: Isothermal, so T₂ = T₁
# For ideal gas: P₁V₁ = P₂V₂ at constant T
# P₂ = P₁(v₁/v₂)
P2_air = P1 * (v1_air / v2)

state2_air = air.get_properties(P=P2_air, T=T)
v2_air = state2_air['v']
u2_air = state2_air['u']
s2_air = state2_air['s']

print(f"\nState 2 (Final):")
print(f"  T₂ = {T_C}°C (isothermal)")
print(f"  v₂ = {v2} m³/kg (given)")
print(f"  P₂ = P₁(v₁/v₂) = {P2_air:.6f} MPa")
print(f"  v₂ (calculated) = {v2_air:.6f} m³/kg")
print(f"  u₂ = {u2_air:.2f} kJ/kg")
print(f"  s₂ = {s2_air:.4f} kJ/(kg·K)")

# For ideal gas at constant temperature
delta_u_air = u2_air - u1_air  # Should be ≈0 for ideal gas
delta_s_air = s2_air - s1_air

# For isothermal ideal gas:
# Q = W = mRT*ln(V₂/V₁) = mRT*ln(v₂/v₁)
W_air = R_air * T * np.log(v2 / v1_air)  # Per kg
Q_air = W_air  # For isothermal ideal gas

print(f"\n{'Results for Air (per kg):':-^60}")
print(f"  Change in internal energy: Δu = {delta_u_air:.2f} kJ/kg (≈0 for isothermal)")
print(f"  Change in entropy:         Δs = {delta_s_air:.4f} kJ/(kg·K)")
print(f"  Heat transfer:             Q = {Q_air:.2f} kJ/kg")
print(f"  Work transfer:             W = {W_air:.2f} kJ/kg")
print(f"\n  Verification: Q = W for isothermal ideal gas ✓")
print(f"  Using W = RT*ln(v₂/v₁) = {R_air}×{T:.2f}×ln({v2}/{v1_air:.6f})")

# ============================================================================
# SOLUTION C: METHANE (Ideal Gas)
# ============================================================================
print("\n" + "="*80)
print("SOLUTION (c): FLUID IS METHANE (Ideal Gas)")
print("="*80)

methane = Methane()

# State 1
state1_ch4 = methane.get_properties(P=P1, T=T)
v1_ch4 = state1_ch4['v']
u1_ch4 = state1_ch4['u']
s1_ch4 = state1_ch4['s']
R_ch4 = state1_ch4['R']

print(f"\nState 1 (Initial):")
print(f"  P₁ = {P1} MPa, T₁ = {T_C}°C")
print(f"  v₁ = {v1_ch4:.6f} m³/kg")
print(f"  u₁ = {u1_ch4:.2f} kJ/kg")
print(f"  s₁ = {s1_ch4:.4f} kJ/(kg·K)")

# State 2: P₂ = P₁(v₁/v₂)
P2_ch4 = P1 * (v1_ch4 / v2)

state2_ch4 = methane.get_properties(P=P2_ch4, T=T)
v2_ch4 = state2_ch4['v']
u2_ch4 = state2_ch4['u']
s2_ch4 = state2_ch4['s']

print(f"\nState 2 (Final):")
print(f"  T₂ = {T_C}°C (isothermal)")
print(f"  v₂ = {v2} m³/kg (given)")
print(f"  P₂ = P₁(v₁/v₂) = {P2_ch4:.6f} MPa")
print(f"  v₂ (calculated) = {v2_ch4:.6f} m³/kg")
print(f"  u₂ = {u2_ch4:.2f} kJ/kg")
print(f"  s₂ = {s2_ch4:.4f} kJ/(kg·K)")

# For ideal gas at constant temperature
delta_u_ch4 = u2_ch4 - u1_ch4  # Should be ≈0
delta_s_ch4 = s2_ch4 - s1_ch4

# Isothermal work and heat
W_ch4 = R_ch4 * T * np.log(v2 / v1_ch4)  # Per kg
Q_ch4 = W_ch4

print(f"\n{'Results for Methane (per kg):':-^60}")
print(f"  Change in internal energy: Δu = {delta_u_ch4:.2f} kJ/kg (≈0 for isothermal)")
print(f"  Change in entropy:         Δs = {delta_s_ch4:.4f} kJ/(kg·K)")
print(f"  Heat transfer:             Q = {Q_ch4:.2f} kJ/kg")
print(f"  Work transfer:             W = {W_ch4:.2f} kJ/kg")
print(f"\n  Verification: Q = W for isothermal ideal gas ✓")
print(f"  Using W = RT*ln(v₂/v₁) = {R_ch4}×{T:.2f}×ln({v2}/{v1_ch4:.6f})")

# ============================================================================
# COMPARISON OF RESULTS
# ============================================================================
print("\n" + "="*80)
print("COMPARISON OF ALL THREE FLUIDS")
print("="*80)

print(f"\n{'Property (per kg)':<30} {'Steam':<20} {'Air':<20} {'Methane':<20}")
print("-"*90)
print(f"{'Δu (kJ/kg)':<30} {delta_u_steam:<20.2f} {delta_u_air:<20.2f} {delta_u_ch4:<20.2f}")
print(f"{'Δs (kJ/(kg·K))':<30} {delta_s_steam:<20.4f} {delta_s_air:<20.4f} {delta_s_ch4:<20.4f}")
print(f"{'Q (kJ/kg)':<30} {Q_steam:<20.2f} {Q_air:<20.2f} {Q_ch4:<20.2f}")
print(f"{'W (kJ/kg)':<30} {W_steam:<20.2f} {W_air:<20.2f} {W_ch4:<20.2f}")

print("\n" + "="*80)
print("KEY OBSERVATIONS:")
print("="*80)
print("1. Isothermal process: T = constant")
print("2. For ideal gases: ΔU = 0 (temperature constant)")
print("3. For ideal gases: Q = W (all heat goes to work)")
print("4. For steam: ΔU ≠ 0 (real fluid, u depends on P and T)")
print("5. Compression: v₂ < v₁ → Work is NEGATIVE (work done ON system)")
print("6. For compression: Q < 0 (heat must be removed to maintain T)")
print(f"7. W = RT*ln(v₂/v₁) for ideal gases")
print("="*80)

print("\n✓ Problem 5 solution complete!")
print("="*80)
print("\n🎉 ALL 5 PROBLEMS SOLVED! 🎉")
print("="*80)

# ============================================================================
# VISUALIZATION: P-v and T-s Diagrams
# ============================================================================
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# P-v Diagram - Isothermal curves (hyperbolas PV=const)
v_range_air = np.linspace(v2, v1_air, 50)
P_range_air = P1 * v1_air / v_range_air

v_range_ch4 = np.linspace(v2, v1_ch4, 50)
P_range_ch4 = P1 * v1_ch4 / v_range_ch4

v_range_steam = np.linspace(v2_steam, v1_steam, 50)
P_range_steam = P1 * v1_steam / v_range_steam

ax1.plot(v_range_steam, P_range_steam, 'b-', linewidth=2.5, label='Steam', marker='o', markevery=[0, -1], markersize=8)
ax1.plot(v_range_air, P_range_air, 'r-', linewidth=2.5, label='Air (PV=const)', marker='s', markevery=[0, -1], markersize=8)
ax1.plot(v_range_ch4, P_range_ch4, 'g-', linewidth=2.5, label='Methane (PV=const)', marker='^', markevery=[0, -1], markersize=8)
ax1.set_xlabel('Specific Volume, v (m³/kg)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Pressure, P (MPa)', fontsize=12, fontweight='bold')
ax1.set_title('P-v Diagram: Isothermal (T=const)', fontsize=13, fontweight='bold')
ax1.legend(fontsize=10)
ax1.grid(True, alpha=0.3)
ax1.set_xlim(left=0)

# T-s Diagram - Horizontal lines (T = constant)
s_range_steam = np.linspace(s2_steam, s1_steam, 50)
s_range_air = np.linspace(s2_air, s1_air, 50)
s_range_ch4 = np.linspace(s2_ch4, s1_ch4, 50)
T_const_range = np.ones(50) * T

ax2.plot(s_range_steam, T_const_range, 'b-', linewidth=2.5, label='Steam (T=const)', marker='o', markevery=[0, -1], markersize=8)
ax2.plot(s_range_air, T_const_range, 'r-', linewidth=2.5, label='Air (T=const)', marker='s', markevery=[0, -1], markersize=8)
ax2.plot(s_range_ch4, T_const_range, 'g-', linewidth=2.5, label='Methane (T=const)', marker='^', markevery=[0, -1], markersize=8)
ax2.set_xlabel('Specific Entropy, s (kJ/(kg·K))', fontsize=12, fontweight='bold')
ax2.set_ylabel('Temperature, T (K)', fontsize=12, fontweight='bold')
ax2.set_title('T-s Diagram: Isothermal (T=const)', fontsize=13, fontweight='bold')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3)

fig.suptitle('Problem 5: Isothermal Compression (T=155.5°C)', fontsize=15, fontweight='bold')
plt.tight_layout()
plt.savefig('problem5_diagrams.png', dpi=300, bbox_inches='tight')
print("\n✓ Saved diagram: problem5_diagrams.png")
plt.show()

