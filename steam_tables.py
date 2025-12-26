"""
Steam Tables and Water Properties Module
Uses IAPWS standard for accurate water/steam properties
Includes interpolation for custom tabulated data if needed
"""

from iapws import IAPWS97
import numpy as np
from scipy.interpolate import interp1d, interp2d


class SteamTable:
    """
    Complete steam table implementation with all thermodynamic properties
    Can work with temperature-pressure, temperature-quality, or pressure-quality inputs
    """
    
    def __init__(self):
        """Initialize the steam table calculator"""
        pass
    
    def get_properties(self, P=None, T=None, x=None, h=None, s=None):
        """
        Get all thermodynamic properties given two independent properties
        
        Parameters:
        -----------
        P : float, optional
            Pressure in MPa
        T : float, optional
            Temperature in K (Kelvin)
        x : float, optional
            Quality (dryness fraction) 0-1, only for two-phase region
        h : float, optional
            Specific enthalpy in kJ/kg
        s : float, optional
            Specific entropy in kJ/(kg·K)
            
        Returns:
        --------
        dict : Dictionary containing all thermodynamic properties:
            - T: Temperature (K)
            - P: Pressure (MPa)
            - h: Specific enthalpy (kJ/kg)
            - s: Specific entropy (kJ/(kg·K))
            - v: Specific volume (m³/kg)
            - u: Specific internal energy (kJ/kg)
            - x: Quality (if two-phase)
            - phase: Phase description
        """
        
        # Determine which constructor to use based on inputs
        try:
            if P is not None and T is not None:
                # P-T specification
                steam = IAPWS97(P=P, T=T)
            elif P is not None and x is not None:
                # P-x specification (two-phase)
                steam = IAPWS97(P=P, x=x)
            elif T is not None and x is not None:
                # T-x specification (two-phase)
                steam = IAPWS97(T=T, x=x)
            elif P is not None and h is not None:
                # P-h specification
                steam = IAPWS97(P=P, h=h)
            elif P is not None and s is not None:
                # P-s specification
                steam = IAPWS97(P=P, s=s)
            elif T is not None and h is not None:
                # T-h specification
                steam = IAPWS97(T=T, h=h)
            elif T is not None and s is not None:
                # T-s specification
                steam = IAPWS97(T=T, s=s)
            elif h is not None and s is not None:
                # h-s specification
                steam = IAPWS97(h=h, s=s)
            else:
                raise ValueError("Must provide exactly two independent properties")
            
            # Extract all properties
            properties = {
                'T': steam.T,              # Temperature (K)
                'T_C': steam.T - 273.15,   # Temperature (°C)
                'P': steam.P,              # Pressure (MPa)
                'h': steam.h,              # Specific enthalpy (kJ/kg)
                's': steam.s,              # Specific entropy (kJ/(kg·K))
                'v': steam.v,              # Specific volume (m³/kg)
                'u': steam.u,              # Specific internal energy (kJ/kg)
                'rho': steam.rho,          # Density (kg/m³)
                'cp': steam.cp,            # Specific heat at constant pressure (kJ/(kg·K))
                'cv': steam.cv,            # Specific heat at constant volume (kJ/(kg·K))
                'w': steam.w,              # Speed of sound (m/s)
                'x': steam.x,              # Quality (only meaningful in two-phase)
                'phase': self._get_phase_description(steam)
            }
            
            return properties
            
        except Exception as e:
            raise ValueError(f"Error calculating steam properties: {str(e)}")
    
    def _get_phase_description(self, steam):
        """Get human-readable phase description"""
        if steam.x is not None:
            if steam.x == 0:
                return "Saturated Liquid"
            elif steam.x == 1:
                return "Saturated Vapor"
            elif 0 < steam.x < 1:
                return f"Two-Phase (x={steam.x:.4f})"
        
        # Check if compressed liquid or superheated vapor
        if steam.T < 647.096:  # Below critical temperature
            T_sat = IAPWS97(P=steam.P, x=0).T
            if steam.T < T_sat - 0.01:
                return "Compressed Liquid"
            elif steam.T > T_sat + 0.01:
                return "Superheated Vapor"
        
        return "Supercritical"
    
    def get_saturation_properties(self, P=None, T=None):
        """
        Get saturation properties at given pressure or temperature
        
        Parameters:
        -----------
        P : float, optional
            Saturation pressure in MPa
        T : float, optional
            Saturation temperature in K
            
        Returns:
        --------
        dict : Dictionary with saturated liquid and vapor properties
        """
        
        if P is not None:
            sat_liquid = IAPWS97(P=P, x=0)
            sat_vapor = IAPWS97(P=P, x=1)
        elif T is not None:
            sat_liquid = IAPWS97(T=T, x=0)
            sat_vapor = IAPWS97(T=T, x=1)
        else:
            raise ValueError("Must provide either P or T")
        
        return {
            'liquid': {
                'T': sat_liquid.T,
                'T_C': sat_liquid.T - 273.15,
                'P': sat_liquid.P,
                'h': sat_liquid.h,
                's': sat_liquid.s,
                'v': sat_liquid.v,
                'u': sat_liquid.u,
                'rho': sat_liquid.rho
            },
            'vapor': {
                'T': sat_vapor.T,
                'T_C': sat_vapor.T - 273.15,
                'P': sat_vapor.P,
                'h': sat_vapor.h,
                's': sat_vapor.s,
                'v': sat_vapor.v,
                'u': sat_vapor.u,
                'rho': sat_vapor.rho
            },
            'hfg': sat_vapor.h - sat_liquid.h,  # Latent heat of vaporization
            'sfg': sat_vapor.s - sat_liquid.s,  # Entropy of vaporization
            'vfg': sat_vapor.v - sat_liquid.v   # Volume change
        }
    
    def print_properties(self, properties):
        """Pretty print thermodynamic properties"""
        print("\n" + "="*60)
        print("STEAM/WATER PROPERTIES")
        print("="*60)
        print(f"Phase:                  {properties['phase']}")
        print(f"Temperature:            {properties['T']:.2f} K ({properties['T_C']:.2f} °C)")
        print(f"Pressure:               {properties['P']:.6f} MPa ({properties['P']*10:.4f} bar)")
        print(f"Specific Enthalpy:      {properties['h']:.2f} kJ/kg")
        print(f"Specific Entropy:       {properties['s']:.4f} kJ/(kg·K)")
        print(f"Specific Volume:        {properties['v']:.6f} m³/kg")
        print(f"Specific Internal Energy: {properties['u']:.2f} kJ/kg")
        print(f"Density:                {properties['rho']:.2f} kg/m³")
        
        # Cp, Cv, and speed of sound may be None in two-phase region
        if properties['cp'] is not None:
            print(f"Cp:                     {properties['cp']:.4f} kJ/(kg·K)")
        else:
            print(f"Cp:                     N/A (two-phase)")
        
        if properties['cv'] is not None:
            print(f"Cv:                     {properties['cv']:.4f} kJ/(kg·K)")
        else:
            print(f"Cv:                     N/A (two-phase)")
        
        if properties['w'] is not None:
            print(f"Speed of Sound:         {properties['w']:.2f} m/s")
        else:
            print(f"Speed of Sound:         N/A (two-phase)")
        
        if properties['x'] is not None and 0 <= properties['x'] <= 1:
            print(f"Quality (x):            {properties['x']:.4f}")
        print("="*60 + "\n")


class CustomSteamTableInterpolator:
    """
    Interpolator for custom tabulated steam data
    Use when specific table data is provided that's not in IAPWS
    """
    
    def __init__(self, table_data):
        """
        Initialize with custom table data
        
        Parameters:
        -----------
        table_data : dict
            Dictionary with arrays for each property
            Example: {'T': [...], 'P': [...], 'h': [...], 's': [...], 'v': [...]}
        """
        self.table_data = table_data
        self._build_interpolators()
    
    def _build_interpolators(self):
        """Build interpolation functions for all properties"""
        self.interpolators = {}
        
        # Assuming table organized by temperature and pressure
        if 'T' in self.table_data and 'P' in self.table_data:
            T_unique = np.unique(self.table_data['T'])
            P_unique = np.unique(self.table_data['P'])
            
            for prop in self.table_data:
                if prop not in ['T', 'P']:
                    # Create 2D grid for interpolation
                    values = np.array(self.table_data[prop])
                    self.interpolators[prop] = interp2d(
                        self.table_data['T'], 
                        self.table_data['P'], 
                        values, 
                        kind='linear'
                    )
    
    def interpolate(self, T, P, property_name):
        """
        Interpolate a specific property at given T and P
        
        Parameters:
        -----------
        T : float
            Temperature
        P : float
            Pressure
        property_name : str
            Name of property to interpolate ('h', 's', 'v', etc.)
            
        Returns:
        --------
        float : Interpolated value
        """
        if property_name not in self.interpolators:
            raise ValueError(f"Property {property_name} not available")
        
        return float(self.interpolators[property_name](T, P))


# Example usage and testing
if __name__ == "__main__":
    # Initialize steam table
    st = SteamTable()
    
    print("EXAMPLE 1: Superheated steam at 3 MPa and 300°C")
    props1 = st.get_properties(P=3.0, T=300+273.15)
    st.print_properties(props1)
    
    print("\nEXAMPLE 2: Saturated liquid at 150°C")
    props2 = st.get_properties(T=150+273.15, x=0)
    st.print_properties(props2)
    
    print("\nEXAMPLE 3: Two-phase mixture at 1 MPa with quality 0.8")
    props3 = st.get_properties(P=1.0, x=0.8)
    st.print_properties(props3)
    
    print("\nEXAMPLE 4: Saturation properties at 2 MPa")
    sat_props = st.get_saturation_properties(P=2.0)
    print("="*60)
    print("SATURATION PROPERTIES AT 2 MPa")
    print("="*60)
    print(f"Saturation Temperature: {sat_props['liquid']['T_C']:.2f} °C")
    print(f"\nSaturated Liquid:")
    print(f"  h_f = {sat_props['liquid']['h']:.2f} kJ/kg")
    print(f"  s_f = {sat_props['liquid']['s']:.4f} kJ/(kg·K)")
    print(f"  v_f = {sat_props['liquid']['v']:.6f} m³/kg")
    print(f"\nSaturated Vapor:")
    print(f"  h_g = {sat_props['vapor']['h']:.2f} kJ/kg")
    print(f"  s_g = {sat_props['vapor']['s']:.4f} kJ/(kg·K)")
    print(f"  v_g = {sat_props['vapor']['v']:.6f} m³/kg")
    print(f"\nLatent Heat: h_fg = {sat_props['hfg']:.2f} kJ/kg")
    print("="*60)
