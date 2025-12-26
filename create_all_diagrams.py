"""
Comprehensive Thermodynamic Process Diagrams
=============================================
Creates P-v and T-s diagrams for all 5 problems showing process paths
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from steam_tables import SteamTable
from ideal_gas import Air, Methane

# Initialize
st = SteamTable()
air = Air()
methane = Methane()

# Create comprehensive figure with all 5 problems
fig = plt.figure(figsize=(20, 12))
fig.suptitle('Thermodynamic Processes: P-v and T-s Diagrams', 
             fontsize=18, fontweight='bold', y=0.98)

# ============================================================================
# PROBLEM 1: Constant Volume Process
# ============================================================================
# Air: P1=1.0 MPa, T1=250°C → P2=0.35 MPa, v=const
P1_p1 = 1.0
T1_p1 = 250 + 273.15
P2_p1 = 0.35

state1_air_p1 = air.get_properties(P=P1_p1, T=T1_p1)
T2_air_p1 = T1_p1 * (P2_p1/P1_p1)
state2_air_p1 = air.get_properties(P=P2_p1, T=T2_air_p1)

# P-v diagram - Problem 1
ax1 = plt.subplot(2, 5, 1)
v_const = state1_air_p1['v']
P_range = np.linspace(P2_p1, P1_p1, 50)
v_range = np.ones_like(P_range) * v_const

ax1.plot(v_range, P_range, 'b-', linewidth=3, label='Air')
ax1.plot(v_const, P1_p1, 'ro', markersize=10, label='State 1')
ax1.plot(v_const, P2_p1, 'rs', markersize=10, label='State 2')
ax1.arrow(v_const, P1_p1-0.05, 0, -0.5, head_width=0.01, head_length=0.03, fc='blue', ec='blue')
ax1.set_xlabel('v (m³/kg)', fontweight='bold')
ax1.set_ylabel('P (MPa)', fontweight='bold')
ax1.set_title('Problem 1: Constant Volume\n(Isochoric)', fontweight='bold', fontsize=11)
ax1.grid(True, alpha=0.3)
ax1.set_xlim(left=0)

# T-s diagram - Problem 1
ax6 = plt.subplot(2, 5, 6)
s1_air_p1 = state1_air_p1['s']
s2_air_p1 = state2_air_p1['s']
cv_air = state1_air_p1['cv']

s_range_p1 = np.linspace(s2_air_p1, s1_air_p1, 50)
T_range_p1 = T1_p1 * np.exp((s_range_p1 - s1_air_p1) / cv_air)

ax6.plot(s_range_p1, T_range_p1, 'b-', linewidth=3)
ax6.plot(s1_air_p1, T1_p1, 'ro', markersize=10)
ax6.plot(s2_air_p1, T2_air_p1, 'rs', markersize=10)
ax6.set_xlabel('s (kJ/(kg·K))', fontweight='bold')
ax6.set_ylabel('T (K)', fontweight='bold')
ax6.grid(True, alpha=0.3)

# ============================================================================
# PROBLEM 2: Constant Pressure Process
# ============================================================================
# Air: P=0.7 MPa, T1=165°C, V2=2*V1
P_p2 = 0.7
T1_p2 = 165 + 273.15
V_ratio = 2.0

state1_air_p2 = air.get_properties(P=P_p2, T=T1_p2)
T2_air_p2 = T1_p2 * V_ratio
state2_air_p2 = air.get_properties(P=P_p2, T=T2_air_p2)

# P-v diagram - Problem 2
ax2 = plt.subplot(2, 5, 2)
v_range_p2 = np.linspace(state1_air_p2['v'], state2_air_p2['v'], 50)
P_range_p2 = np.ones_like(v_range_p2) * P_p2

ax2.plot(v_range_p2, P_range_p2, 'g-', linewidth=3, label='Air')
ax2.plot(state1_air_p2['v'], P_p2, 'ro', markersize=10)
ax2.plot(state2_air_p2['v'], P_p2, 'rs', markersize=10)
ax2.arrow(state1_air_p2['v']+0.05, P_p2, 0.3, 0, head_width=0.02, head_length=0.03, fc='green', ec='green')
ax2.set_xlabel('v (m³/kg)', fontweight='bold')
ax2.set_ylabel('P (MPa)', fontweight='bold')
ax2.set_title('Problem 2: Constant Pressure\n(Isobaric)', fontweight='bold', fontsize=11)
ax2.grid(True, alpha=0.3)
ax2.set_xlim(left=0)

# T-s diagram - Problem 2
ax7 = plt.subplot(2, 5, 7)
s_range_p2 = np.linspace(state1_air_p2['s'], state2_air_p2['s'], 50)
cp_air = state1_air_p2['cp']
T_range_p2 = T1_p2 * np.exp((s_range_p2 - state1_air_p2['s']) / cp_air)

ax7.plot(s_range_p2, T_range_p2, 'g-', linewidth=3)
ax7.plot(state1_air_p2['s'], T1_p2, 'ro', markersize=10)
ax7.plot(state2_air_p2['s'], T2_air_p2, 'rs', markersize=10)
ax7.set_xlabel('s (kJ/(kg·K))', fontweight='bold')
ax7.set_ylabel('T (K)', fontweight='bold')
ax7.grid(True, alpha=0.3)

# ============================================================================
# PROBLEM 3: Polytropic Process (n=1.25)
# ============================================================================
# Air: P1=1.5 MPa, T1=198.3°C, P2=0.15 MPa, n=1.25
P1_p3 = 1.5
T1_p3 = 198.3 + 273.15
P2_p3 = 0.15
n = 1.25

state1_air_p3 = air.get_properties(P=P1_p3, T=T1_p3)
T2_air_p3 = T1_p3 * (P2_p3/P1_p3)**((n-1)/n)
state2_air_p3 = air.get_properties(P=P2_p3, T=T2_air_p3)

# P-v diagram - Problem 3
ax3 = plt.subplot(2, 5, 3)
V1_p3 = state1_air_p3['v']
V2_p3 = state2_air_p3['v']
v_range_p3 = np.linspace(V1_p3, V2_p3, 50)
P_range_p3 = P1_p3 * (V1_p3 / v_range_p3)**n

ax3.plot(v_range_p3, P_range_p3, 'r-', linewidth=3, label='Air (n=1.25)')
ax3.plot(V1_p3, P1_p3, 'ro', markersize=10)
ax3.plot(V2_p3, P2_p3, 'rs', markersize=10)
ax3.set_xlabel('v (m³/kg)', fontweight='bold')
ax3.set_ylabel('P (MPa)', fontweight='bold')
ax3.set_title('Problem 3: Polytropic\n(n=1.25)', fontweight='bold', fontsize=11)
ax3.grid(True, alpha=0.3)
ax3.set_xlim(left=0)

# T-s diagram - Problem 3
ax8 = plt.subplot(2, 5, 8)
s_range_p3 = np.linspace(state1_air_p3['s'], state2_air_p3['s'], 50)
T_range_p3 = np.linspace(T1_p3, T2_air_p3, 50)

ax8.plot(s_range_p3, T_range_p3, 'r-', linewidth=3)
ax8.plot(state1_air_p3['s'], T1_p3, 'ro', markersize=10)
ax8.plot(state2_air_p3['s'], T2_air_p3, 'rs', markersize=10)
ax8.set_xlabel('s (kJ/(kg·K))', fontweight='bold')
ax8.set_ylabel('T (K)', fontweight='bold')
ax8.grid(True, alpha=0.3)

# ============================================================================
# PROBLEM 4: Adiabatic/Isentropic Process
# ============================================================================
# Air: Same as Problem 3 but with γ instead of n
gamma_air = state1_air_p3['gamma']
T2_air_p4 = T1_p3 * (P2_p3/P1_p3)**((gamma_air-1)/gamma_air)
state2_air_p4 = air.get_properties(P=P2_p3, T=T2_air_p4)

# P-v diagram - Problem 4
ax4 = plt.subplot(2, 5, 4)
V2_p4 = state2_air_p4['v']
v_range_p4 = np.linspace(V1_p3, V2_p4, 50)
P_range_p4 = P1_p3 * (V1_p3 / v_range_p4)**gamma_air

ax4.plot(v_range_p4, P_range_p4, 'm-', linewidth=3, label='Air (γ=1.40)')
ax4.plot(V1_p3, P1_p3, 'ro', markersize=10)
ax4.plot(V2_p4, P2_p3, 'rs', markersize=10)
ax4.set_xlabel('v (m³/kg)', fontweight='bold')
ax4.set_ylabel('P (MPa)', fontweight='bold')
ax4.set_title('Problem 4: Adiabatic\n(Isentropic)', fontweight='bold', fontsize=11)
ax4.grid(True, alpha=0.3)
ax4.set_xlim(left=0)

# T-s diagram - Problem 4 (horizontal line - constant entropy)
ax9 = plt.subplot(2, 5, 9)
s_const = state1_air_p3['s']
T_range_p4_ts = np.linspace(T2_air_p4, T1_p3, 50)
s_range_p4 = np.ones_like(T_range_p4_ts) * s_const

ax9.plot(s_range_p4, T_range_p4_ts, 'm-', linewidth=3)
ax9.plot(s_const, T1_p3, 'ro', markersize=10)
ax9.plot(s_const, T2_air_p4, 'rs', markersize=10)
ax9.arrow(s_const, T1_p3-10, 0, -100, head_width=0.02, head_length=10, fc='magenta', ec='magenta')
ax9.set_xlabel('s (kJ/(kg·K))', fontweight='bold')
ax9.set_ylabel('T (K)', fontweight='bold')
ax9.set_title('s = constant', fontsize=10, style='italic')
ax9.grid(True, alpha=0.3)

# ============================================================================
# PROBLEM 5: Isothermal Process
# ============================================================================
# Air: T=155.5°C, P1=0.1 MPa, v2=0.28 m³/kg
T_p5 = 155.5 + 273.15
P1_p5 = 0.1
v2_p5 = 0.28

state1_air_p5 = air.get_properties(P=P1_p5, T=T_p5)
P2_p5 = P1_p5 * (state1_air_p5['v'] / v2_p5)
state2_air_p5 = air.get_properties(P=P2_p5, T=T_p5)

# P-v diagram - Problem 5 (hyperbola PV=const)
ax5 = plt.subplot(2, 5, 5)
v_range_p5 = np.linspace(v2_p5, state1_air_p5['v'], 50)
P_range_p5 = P1_p5 * state1_air_p5['v'] / v_range_p5

ax5.plot(v_range_p5, P_range_p5, 'c-', linewidth=3, label='Air')
ax5.plot(state1_air_p5['v'], P1_p5, 'ro', markersize=10)
ax5.plot(v2_p5, P2_p5, 'rs', markersize=10)
ax5.arrow(state1_air_p5['v']-0.1, P1_p5, -0.3, 0.1, head_width=0.01, head_length=0.03, fc='cyan', ec='cyan')
ax5.set_xlabel('v (m³/kg)', fontweight='bold')
ax5.set_ylabel('P (MPa)', fontweight='bold')
ax5.set_title('Problem 5: Isothermal\n(T=const)', fontweight='bold', fontsize=11)
ax5.grid(True, alpha=0.3)
ax5.set_xlim(left=0)

# T-s diagram - Problem 5 (horizontal line - constant temperature)
ax10 = plt.subplot(2, 5, 10)
T_const = T_p5
s_range_p5 = np.linspace(state2_air_p5['s'], state1_air_p5['s'], 50)
T_range_p5 = np.ones_like(s_range_p5) * T_const

ax10.plot(s_range_p5, T_range_p5, 'c-', linewidth=3)
ax10.plot(state1_air_p5['s'], T_const, 'ro', markersize=10)
ax10.plot(state2_air_p5['s'], T_const, 'rs', markersize=10)
ax10.arrow(state1_air_p5['s']-0.05, T_const, -0.2, 0, head_width=5, head_length=0.02, fc='cyan', ec='cyan')
ax10.set_xlabel('s (kJ/(kg·K))', fontweight='bold')
ax10.set_ylabel('T (K)', fontweight='bold')
ax10.set_title('T = constant', fontsize=10, style='italic')
ax10.grid(True, alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig('all_processes_diagrams.png', dpi=300, bbox_inches='tight')
print("✓ Saved: all_processes_diagrams.png")

# ============================================================================
# Create comparison plots for all 5 processes on same axes
# ============================================================================
fig2, (ax_pv, ax_ts) = plt.subplots(1, 2, figsize=(16, 7))
fig2.suptitle('Comparison of All 5 Thermodynamic Processes (Air)', 
              fontsize=16, fontweight='bold')

# P-v comparison
ax_pv.plot(v_range, P_range, 'b-', linewidth=2.5, label='1: Constant Volume', marker='o', markevery=[0, -1], markersize=8)
ax_pv.plot(v_range_p2, P_range_p2, 'g-', linewidth=2.5, label='2: Constant Pressure', marker='s', markevery=[0, -1], markersize=8)
ax_pv.plot(v_range_p3, P_range_p3, 'r-', linewidth=2.5, label='3: Polytropic (n=1.25)', marker='^', markevery=[0, -1], markersize=8)
ax_pv.plot(v_range_p4, P_range_p4, 'm-', linewidth=2.5, label='4: Adiabatic (γ=1.40)', marker='d', markevery=[0, -1], markersize=8)
ax_pv.plot(v_range_p5, P_range_p5, 'c-', linewidth=2.5, label='5: Isothermal', marker='*', markevery=[0, -1], markersize=10)

ax_pv.set_xlabel('Specific Volume, v (m³/kg)', fontsize=13, fontweight='bold')
ax_pv.set_ylabel('Pressure, P (MPa)', fontsize=13, fontweight='bold')
ax_pv.set_title('P-v Diagram', fontsize=14, fontweight='bold')
ax_pv.legend(fontsize=11, loc='best')
ax_pv.grid(True, alpha=0.3, linestyle='--')
ax_pv.set_xlim(left=0)

# T-s comparison
ax_ts.plot(s_range_p1, T_range_p1, 'b-', linewidth=2.5, label='1: Constant Volume')
ax_ts.plot(s_range_p2, T_range_p2, 'g-', linewidth=2.5, label='2: Constant Pressure')
ax_ts.plot(s_range_p3, T_range_p3, 'r-', linewidth=2.5, label='3: Polytropic (n=1.25)')
ax_ts.plot(s_range_p4, T_range_p4_ts, 'm-', linewidth=2.5, label='4: Adiabatic (s=const)')
ax_ts.plot(s_range_p5, T_range_p5, 'c-', linewidth=2.5, label='5: Isothermal (T=const)')

ax_ts.set_xlabel('Specific Entropy, s (kJ/(kg·K))', fontsize=13, fontweight='bold')
ax_ts.set_ylabel('Temperature, T (K)', fontsize=13, fontweight='bold')
ax_ts.set_title('T-s Diagram', fontsize=14, fontweight='bold')
ax_ts.legend(fontsize=11, loc='best')
ax_ts.grid(True, alpha=0.3, linestyle='--')

plt.tight_layout()
plt.savefig('comparison_all_processes.png', dpi=300, bbox_inches='tight')
print("✓ Saved: comparison_all_processes.png")

plt.show()

print("\n" + "="*80)
print("DIAGRAMS COMPLETE!")
print("="*80)
print("Created:")
print("  1. all_processes_diagrams.png - Individual P-v and T-s for each problem")
print("  2. comparison_all_processes.png - All processes overlaid on same axes")
print("="*80)
