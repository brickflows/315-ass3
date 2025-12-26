// ===== Thermodynamics Calculator Engine =====

/**
 * Ideal Gas Class
 * Handles Air and Methane properties
 */
class IdealGas {
    constructor(name, M, R_specific, cp_constant) {
        this.name = name;
        this.M = M;  // Molecular weight (kg/kmol)
        this.R_specific = R_specific;  // kJ/(kg·K)
        this.cp_constant = cp_constant;  // kJ/(kg·K)
        this.cv_constant = cp_constant - R_specific;
        this.gamma = cp_constant / this.cv_constant;
    }

    getProperties(P, T) {
        // P in MPa, T in K
        const P_kPa = P * 1000;
        const cp = this.cp_constant;
        const cv = this.cv_constant;
        const gamma = this.gamma;

        // Ideal gas law: Pv = RT
        const v = (this.R_specific * T) / P_kPa;  // m³/kg
        const rho = 1 / v;  // kg/m³

        // Internal energy and enthalpy
        const u = cv * T;  // kJ/kg
        const h = cp * T;  // kJ/kg

        // Entropy (reference at T0=298.15 K, P0=0.101325 MPa)
        const T0 = 298.15;
        const P0 = 0.101325;
        const s = cp * Math.log(T / T0) - this.R_specific * Math.log(P / P0);

        return {
            gas: this.name,
            T: T,
            T_C: T - 273.15,
            P: P,
            P_kPa: P_kPa,
            h: h,
            s: s,
            u: u,
            v: v,
            rho: rho,
            cp: cp,
            cv: cv,
            gamma: gamma,
            R: this.R_specific,
            M: this.M
        };
    }
}

/**
 * Air Class
 */
class Air extends IdealGas {
    constructor() {
        const M = 28.97;  // kg/kmol
        const R_universal = 8.314;  // kJ/(kmol·K)
        const R_specific = R_universal / M;  // ≈ 0.287 kJ/(kg·K)
        const cp_constant = 1.005;  // kJ/(kg·K)

        super("Air", M, R_specific, cp_constant);
    }
}

/**
 * Methane Class
 */
class Methane extends IdealGas {
    constructor() {
        const M = 16.04;  // kg/kmol
        const R_universal = 8.314;  // kJ/(kmol·K)
        const R_specific = R_universal / M;  // ≈ 0.5183 kJ/(kg·K)
        const cp_constant = 2.254;  // kJ/(kg·K)

        super("Methane", M, R_specific, cp_constant);
    }
}

/**
 * Simplified Steam Properties Class
 * Uses approximations for steam properties
 */
class SteamProperties {
    constructor() {
        // Critical point
        this.P_crit = 22.064;  // MPa
        this.T_crit = 647.096;  // K
    }

    /**
     * Get saturation temperature from pressure (simplified)
     */
    getSaturationTemp(P) {
        // Simplified Antoine equation for water
        // T_sat = B / (A - log10(P)) - C
        // Coefficients for water (P in MPa, T in K)
        const A = 5.40221;
        const B = 1838.675;
        const C = -31.737;

        const P_bar = P * 10;  // Convert MPa to bar
        const T_sat = B / (A - Math.log10(P_bar)) + C;

        return T_sat;
    }

    /**
     * Get saturation pressure from temperature (simplified)
     */
    getSaturationPressure(T) {
        // Inverse of Antoine equation
        const A = 5.40221;
        const B = 1838.675;
        const C = -31.737;

        const log10P = A - B / (T - C);
        const P_bar = Math.pow(10, log10P);
        const P_MPa = P_bar / 10;

        return P_MPa;
    }

    /**
     * Get properties (simplified - uses ideal gas for superheated, tables for saturated)
     */
    getProperties(P, T, x = null) {
        const T_sat = this.getSaturationTemp(P);

        let v, h, s, u, phase;

        if (x !== null && x >= 0 && x <= 1) {
            // Two-phase mixture
            phase = `Two-Phase (x=${x.toFixed(4)})`;
            T = T_sat;  // At saturation

            // Simple approximations for saturated properties
            const vf = 0.001;  // Liquid specific volume ≈ 0.001 m³/kg
            const vg = this.getVaporSpecificVolume(P, T_sat);
            v = vf + x * (vg - vf);

            const hf = 4.18 * (T - 273.15);  // Approximate
            const hfg = 2257;  // Approximate latent heat kJ/kg
            h = hf + x * hfg;

            const sf = hf / T;
            const sfg = hfg / T;
            s = sf + x * sfg;

            const uf = hf - P * 1000 * vf;
            const ufg = hfg - P * 1000 * (vg - vf);
            u = uf + x * ufg;

        } else if (T > T_sat + 5) {
            // Superheated steam - use ideal gas approximation
            phase = "Superheated Vapor";
            const R = 0.4615;  // kJ/(kg·K) for steam
            const cp = 1.872;  // kJ/(kg·K) approximate
            const cv = cp - R;

            v = (R * T) / (P * 1000);
            h = cp * T;
            u = cv * T;

            const T0 = 298.15;
            const P0 = 0.101325;
            s = cp * Math.log(T / T0) - R * Math.log(P / P0);

        } else {
            // Saturated or compressed liquid
            phase = "Saturated/Compressed Liquid";
            T = T_sat;
            v = 0.001;  // m³/kg
            h = 4.18 * (T - 273.15);
            u = h - P * 1000 * v;
            s = h / T;
        }

        return {
            T: T,
            T_C: T - 273.15,
            P: P,
            v: v,
            h: h,
            s: s,
            u: u,
            phase: phase,
            x: x
        };
    }

    getVaporSpecificVolume(P, T) {
        // Approximate using ideal gas
        const R = 0.4615;  // kJ/(kg·K)
        return (R * T) / (P * 1000);
    }
}

/**
 * Main Thermodynamics Calculator
 */
class ThermodynamicsCalculator {
    constructor(fluidType) {
        this.setFluid(fluidType);
    }

    setFluid(fluidType) {
        this.fluidType = fluidType;

        if (fluidType === 'air') {
            this.fluid = new Air();
        } else if (fluidType === 'methane') {
            this.fluid = new Methane();
        } else if (fluidType === 'steam') {
            this.fluid = new SteamProperties();
        }
    }

    /**
     * Constant Volume Process
     */
    calculateConstantVolume(params) {
        const { P1, T1, P2, V } = params;

        // Convert temperatures to Kelvin
        const T1_K = T1 + 273.15;

        let state1, state2, results;

        if (this.fluidType === 'steam') {
            state1 = this.fluid.getProperties(P1, T1_K);
            const v1 = state1.v;

            // Calculate mass from m = V / v1
            const m = V / v1;

            // At constant volume, v2 = v1
            const v2 = v1;

            // For steam, find T2 at P2 where v = constant
            // Using ideal gas approximation: P1/T1 = P2/T2
            const T2_K = T1_K * (P2 / P1);
            state2 = this.fluid.getProperties(P2, T2_K);

            const Q = m * (state2.u - state1.u);
            const W = 0;  // No work for constant volume
            const Delta_S = m * (state2.s - state1.s);

            results = { Q, W, Delta_S, T2: T2_K, T2_C: T2_K - 273.15, m };

        } else {
            // Ideal gas
            state1 = this.fluid.getProperties(P1, T1_K);
            const v1 = state1.v;

            // Calculate mass from m = V / v1
            const m = V / v1;

            // For constant volume: P1/T1 = P2/T2
            const T2_K = T1_K * (P2 / P1);
            state2 = this.fluid.getProperties(P2, T2_K);

            const Q = m * (state2.u - state1.u);
            const W = 0;  // No work
            const Delta_S = m * (state2.s - state1.s);

            results = { Q, W, Delta_S, T2: T2_K, T2_C: T2_K - 273.15, m };
        }

        return { state1, state2, results };
    }

    /**
     * Constant Pressure Process
     */
    calculateConstantPressure(params) {
        const { P, T1, m, volumeRatio, x1 } = params;

        const T1_K = T1 + 273.15;

        let state1, state2, results;

        if (this.fluidType === 'steam' && x1 !== undefined) {
            state1 = this.fluid.getProperties(P, T1_K, x1);
            const V1 = m * state1.v;
            const V2 = V1 * volumeRatio;
            const v2 = V2 / m;

            // Find T2 where v = v2 at constant P
            const T2_K = T1_K * volumeRatio;  // Simplified
            state2 = this.fluid.getProperties(P, T2_K);

        } else {
            // Ideal gas
            state1 = this.fluid.getProperties(P, T1_K);

            // For constant pressure: V1/T1 = V2/T2
            const T2_K = T1_K * volumeRatio;
            state2 = this.fluid.getProperties(P, T2_K);
        }

        const W = m * this.fluid.R_specific * (state2.T - state1.T);
        const Q = m * (state2.h - state1.h);
        const Delta_S = m * (state2.s - state1.s);

        results = { Q, W, Delta_S, T2: state2.T, T2_C: state2.T - 273.15 };

        return { state1, state2, results };
    }

    /**
     * Polytropic Process
     */
    calculatePolytropic(params) {
        const { P1, T1, P2, n, m, x1 } = params;

        const T1_K = T1 + 273.15;

        let state1, state2, results;

        if (this.fluidType === 'steam' && x1 !== undefined) {
            state1 = this.fluid.getProperties(P1, T1_K, x1);

            // Polytropic: T2/T1 = (P2/P1)^((n-1)/n)
            const T2_K = T1_K * Math.pow(P2 / P1, (n - 1) / n);
            state2 = this.fluid.getProperties(P2, T2_K);

            const W = -m * (state2.u - state1.u) - m * this.fluid.getProperties(P1, T1_K).h * Math.log(P2 / P1);

        } else {
            // Ideal gas
            state1 = this.fluid.getProperties(P1, T1_K);

            // T2/T1 = (P2/P1)^((n-1)/n)
            const T2_K = T1_K * Math.pow(P2 / P1, (n - 1) / n);
            state2 = this.fluid.getProperties(P2, T2_K);

            // Work: W = mR(T2 - T1) / (1 - n)
            const W = (m * this.fluid.R_specific * (T2_K - T1_K)) / (1 - n);

            // Heat: Q = mCn(T2 - T1) where Cn = cv(γ - n)/(1 - n)
            const Cn = this.fluid.cv_constant * (this.fluid.gamma - n) / (1 - n);
            const Q = m * Cn * (T2_K - T1_K);

            const Delta_S = m * (state2.s - state1.s);

            results = { Q, W, Delta_S, T2: T2_K, T2_C: T2_K - 273.15 };
        }

        return { state1, state2, results };
    }

    /**
     * Adiabatic Process (Isentropic)
     */
    calculateAdiabatic(params) {
        const { P1, T1, P2, m, x1 } = params;

        const T1_K = T1 + 273.15;

        let state1, state2, results;

        if (this.fluidType === 'steam' && x1 !== undefined) {
            state1 = this.fluid.getProperties(P1, T1_K, x1);

            // Isentropic: s2 = s1
            // Use gamma for ideal gas approximation
            const gamma = 1.3;  // Approximate for steam
            const T2_K = T1_K * Math.pow(P2 / P1, (gamma - 1) / gamma);
            state2 = this.fluid.getProperties(P2, T2_K);

        } else {
            // Ideal gas
            state1 = this.fluid.getProperties(P1, T1_K);

            // T2/T1 = (P2/P1)^((γ-1)/γ)
            const gamma = this.fluid.gamma;
            const T2_K = T1_K * Math.pow(P2 / P1, (gamma - 1) / gamma);
            state2 = this.fluid.getProperties(P2, T2_K);
        }

        const W = -m * (state2.u - state1.u);  // W = -ΔU for adiabatic
        const Q = 0;  // Adiabatic
        const Delta_S = m * (state2.s - state1.s);  // Should be ≈ 0

        results = { Q, W, Delta_S, T2: state2.T, T2_C: state2.T - 273.15 };

        return { state1, state2, results };
    }

    /**
     * Isothermal Process
     */
    calculateIsothermal(params) {
        const { T, P1, v2, m } = params;

        const T_K = T + 273.15;

        let state1, state2, results;

        if (this.fluidType === 'steam') {
            state1 = this.fluid.getProperties(P1, T_K);

            // Find P2 where v = v2 at constant T
            // For ideal gas: P2 = P1 * v1 / v2
            const P2 = P1 * state1.v / v2;
            state2 = this.fluid.getProperties(P2, T_K);

        } else {
            // Ideal gas
            state1 = this.fluid.getProperties(P1, T_K);

            // P1*v1 = P2*v2
            const P2 = P1 * state1.v / v2;
            state2 = this.fluid.getProperties(P2, T_K);
        }

        // For isothermal: W = mRT*ln(v2/v1) = mRT*ln(P1/P2) for ideal gas
        const W = m * this.fluid.R_specific * T_K * Math.log(v2 / state1.v);
        const Q = W;  // For isothermal ideal gas: Q = W (ΔU = 0)
        const Delta_S = m * (state2.s - state1.s);

        results = { Q, W, Delta_S, P2: state2.P };

        return { state1, state2, results };
    }
}
