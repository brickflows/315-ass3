"""
Ideal Gas Properties Module
Contains property data and calculations for Air and Methane
"""

import numpy as np
from scipy.interpolate import interp1d


class IdealGas:
    """Base class for ideal gas calculations"""
    
    def __init__(self, name, M, R_specific, cp_coeffs=None):
        """
        Initialize ideal gas
        
        Parameters:
        -----------
        name : str
            Gas name
        M : float
            Molecular weight (kg/kmol)
        R_specific : float
            Specific gas constant (kJ/(kg·K))
        cp_coeffs : dict, optional
            Coefficients for temperature-dependent cp
        """
        self.name = name
        self.M = M  # kg/kmol
        self.R_specific = R_specific  # kJ/(kg·K)
        self.R_universal = 8.314  # kJ/(kmol·K)
        self.cp_coeffs = cp_coeffs
    
    def get_cp(self, T, use_constant=True):
        """
        Get specific heat at constant pressure
        
        Parameters:
        -----------
        T : float
            Temperature in K
        use_constant : bool
            If True, use constant cp; if False, use temperature-dependent
            
        Returns:
        --------
        float : cp in kJ/(kg·K)
        """
        if use_constant or self.cp_coeffs is None:
            return self.cp_constant
        else:
            # Variable cp based on temperature (polynomial fit)
            # cp = a + bT + cT² + dT³
            coeffs = self.cp_coeffs
            return (coeffs['a'] + coeffs['b']*T + 
                   coeffs['c']*T**2 + coeffs['d']*T**3)
    
    def get_cv(self, T, use_constant=True):
        """Get specific heat at constant volume"""
        cp = self.get_cp(T, use_constant)
        return cp - self.R_specific
    
    def get_gamma(self, T, use_constant=True):
        """Get specific heat ratio (γ = cp/cv)"""
        cp = self.get_cp(T, use_constant)
        cv = self.get_cv(T, use_constant)
        return cp / cv
    
    def get_properties(self, P, T, use_constant_cp=True):
        """
        Calculate all thermodynamic properties
        
        Parameters:
        -----------
        P : float
            Pressure in MPa
        T : float
            Temperature in K
        use_constant_cp : bool
            Whether to use constant or variable specific heats
            
        Returns:
        --------
        dict : All thermodynamic properties
        """
        P_kPa = P * 1000  # Convert MPa to kPa
        
        cp = self.get_cp(T, use_constant_cp)
        cv = self.get_cv(T, use_constant_cp)
        gamma = cp / cv
        
        # Using ideal gas law: Pv = RT
        v = (self.R_specific * T) / P_kPa  # Specific volume (m³/kg)
        rho = 1 / v  # Density (kg/m³)
        
        # Internal energy and enthalpy (reference at 0 K)
        u = cv * T  # Specific internal energy (kJ/kg)
        h = cp * T  # Specific enthalpy (kJ/kg)
        
        # Entropy (using reference state at T0=298.15 K, P0=0.101325 MPa)
        T0 = 298.15
        P0 = 0.101325
        s0 = 0  # Reference entropy
        
        if use_constant_cp:
            s = s0 + cp * np.log(T/T0) - self.R_specific * np.log(P/P0)
        else:
            # For variable cp, need to integrate
            s = s0 + self._integrate_cp_over_T(T0, T) - self.R_specific * np.log(P/P0)
        
        return {
            'gas': self.name,
            'T': T,
            'T_C': T - 273.15,
            'P': P,
            'P_kPa': P_kPa,
            'h': h,
            's': s,
            'u': u,
            'v': v,
            'rho': rho,
            'cp': cp,
            'cv': cv,
            'gamma': gamma,
            'R': self.R_specific,
            'M': self.M
        }
    
    def _integrate_cp_over_T(self, T1, T2):
        """Integrate cp/T dT for entropy calculation with variable cp"""
        if self.cp_coeffs is None:
            return self.cp_constant * np.log(T2/T1)
        
        coeffs = self.cp_coeffs
        # ∫(cp/T)dT = a*ln(T) + b*T + c*T²/2 + d*T³/3
        result = (coeffs['a'] * np.log(T2/T1) + 
                 coeffs['b'] * (T2 - T1) +
                 coeffs['c'] * (T2**2 - T1**2) / 2 +
                 coeffs['d'] * (T2**3 - T1**3) / 3)
        return result
    
    def print_properties(self, properties):
        """Pretty print gas properties"""
        print("\n" + "="*60)
        print(f"{properties['gas'].upper()} - IDEAL GAS PROPERTIES")
        print("="*60)
        print(f"Temperature:            {properties['T']:.2f} K ({properties['T_C']:.2f} °C)")
        print(f"Pressure:               {properties['P']:.6f} MPa ({properties['P_kPa']:.2f} kPa)")
        print(f"Specific Enthalpy:      {properties['h']:.2f} kJ/kg")
        print(f"Specific Entropy:       {properties['s']:.4f} kJ/(kg·K)")
        print(f"Specific Internal Energy: {properties['u']:.2f} kJ/kg")
        print(f"Specific Volume:        {properties['v']:.6f} m³/kg")
        print(f"Density:                {properties['rho']:.2f} kg/m³")
        print(f"Cp:                     {properties['cp']:.4f} kJ/(kg·K)")
        print(f"Cv:                     {properties['cv']:.4f} kJ/(kg·K)")
        print(f"Gamma (γ):              {properties['gamma']:.4f}")
        print(f"Gas Constant (R):       {properties['R']:.4f} kJ/(kg·K)")
        print(f"Molecular Weight:       {properties['M']:.3f} kg/kmol")
        print("="*60 + "\n")


class Air(IdealGas):
    """Air as ideal gas"""
    
    def __init__(self, use_variable_cp=False):
        """
        Initialize air properties
        
        Parameters:
        -----------
        use_variable_cp : bool
            If True, enable temperature-dependent specific heats
        """
        # Air properties
        M = 28.97  # kg/kmol
        R_universal = 8.314  # kJ/(kmol·K)
        R_specific = R_universal / M  # kJ/(kg·K) ≈ 0.287
        
        # Constant cp at 300 K
        self.cp_constant = 1.005  # kJ/(kg·K)
        
        # Variable cp coefficients (if needed)
        # cp = a + bT + cT² + dT³ (for T in Kelvin, cp in kJ/(kg·K))
        cp_coeffs = None
        if use_variable_cp:
            # These are example coefficients - adjust based on actual data
            cp_coeffs = {
                'a': 1.04841,
                'b': -3.83719e-4,
                'c': 9.45378e-7,
                'd': -5.49031e-10
            }
        
        super().__init__("Air", M, R_specific, cp_coeffs)


class Methane(IdealGas):
    """Methane (CH4) as ideal gas"""
    
    def __init__(self, use_variable_cp=False):
        """
        Initialize methane properties
        
        Parameters:
        -----------
        use_variable_cp : bool
            If True, enable temperature-dependent specific heats
        """
        # Methane properties
        M = 16.04  # kg/kmol (CH4)
        R_universal = 8.314  # kJ/(kmol·K)
        R_specific = R_universal / M  # kJ/(kg·K) ≈ 0.5183
        
        # Constant cp at 300 K
        self.cp_constant = 2.254  # kJ/(kg·K)
        
        # Variable cp coefficients (if needed)
        cp_coeffs = None
        if use_variable_cp:
            # CH4 polynomial coefficients for cp
            # These are example coefficients - adjust based on actual data
            cp_coeffs = {
                'a': 1.925,
                'b': 5.213e-3,
                'c': -8.855e-7,
                'd': 1.132e-10
            }
        
        super().__init__("Methane", M, R_specific, cp_coeffs)


# Example usage and testing
if __name__ == "__main__":
    print("\n" + "="*60)
    print("IDEAL GAS PROPERTIES - TESTING")
    print("="*60)
    
    # Test Air
    print("\nEXAMPLE 1: Air at 300 K and 0.1 MPa")
    air = Air(use_variable_cp=False)
    air_props = air.get_properties(P=0.1, T=300, use_constant_cp=True)
    air.print_properties(air_props)
    
    print("\nEXAMPLE 2: Air at 600 K and 0.5 MPa")
    air_props2 = air.get_properties(P=0.5, T=600, use_constant_cp=True)
    air.print_properties(air_props2)
    
    # Test Methane
    print("\nEXAMPLE 3: Methane at 300 K and 0.1 MPa")
    methane = Methane(use_variable_cp=False)
    ch4_props = methane.get_properties(P=0.1, T=300, use_constant_cp=True)
    methane.print_properties(ch4_props)
    
    print("\nEXAMPLE 4: Methane at 400 K and 0.2 MPa")
    ch4_props2 = methane.get_properties(P=0.2, T=400, use_constant_cp=True)
    methane.print_properties(ch4_props2)
    
    # Compare gamma values
    print("\n" + "="*60)
    print("SPECIFIC HEAT RATIO COMPARISON")
    print("="*60)
    print(f"Air γ at 300 K:      {air_props['gamma']:.4f}")
    print(f"Methane γ at 300 K:  {ch4_props['gamma']:.4f}")
    print("="*60)
