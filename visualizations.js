// ===== Thermodynamic Diagram Visualizations =====

/**
 * P-v Diagram Plotter
 */
class PVDiagram {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.width = this.canvas.width;
        this.height = this.canvas.height;
        this.padding = 60;
    }

    clear() {
        this.ctx.clearRect(0, 0, this.width, this.height);
    }

    plot(state1, state2, processType, fluidName) {
        this.clear();

        const v1 = state1.v;
        const v2 = state2.v;
        const P1 = state1.P;
        const P2 = state2.P;

        // Determine axis ranges
        const vMin = 0;
        const vMax = Math.max(v1, v2) * 1.3;
        const PMin = 0;
        const PMax = Math.max(P1, P2) * 1.3;

        // Draw grid and axes
        this.drawAxes(vMin, vMax, PMin, PMax, 'v (m³/kg)', 'P (MPa)');

        // Draw process curve
        this.drawProcessCurve(state1, state2, processType, vMin, vMax, PMin, PMax);

        // Draw state points
        this.drawPoint(v1, P1, vMin, vMax, PMin, PMax, '1', '#6366f1');
        this.drawPoint(v2, P2, vMin, vMax, PMin, PMax, '2', '#8b5cf6');

        // Draw title
        this.drawTitle(`P-v Diagram: ${this.getProcessName(processType)} (${fluidName})`);
    }

    drawAxes(xMin, xMax, yMin, yMax, xLabel, yLabel) {
        const ctx = this.ctx;
        const p = this.padding;

        // Set style
        ctx.strokeStyle = '#475569';
        ctx.fillStyle = '#cbd5e1';
        ctx.lineWidth = 2;
        ctx.font = '14px Inter';

        // Draw axes
        ctx.beginPath();
        ctx.moveTo(p, this.height - p);
        ctx.lineTo(this.width - p, this.height - p);
        ctx.moveTo(p, this.height - p);
        ctx.lineTo(p, p);
        ctx.stroke();

        // Draw grid
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 0.5;
        const gridLines = 5;

        for (let i = 1; i <= gridLines; i++) {
            const x = p + (this.width - 2 * p) * i / gridLines;
            const y = this.height - p - (this.height - 2 * p) * i / gridLines;

            ctx.beginPath();
            ctx.moveTo(x, this.height - p);
            ctx.lineTo(x, p);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(p, y);
            ctx.lineTo(this.width - p, y);
            ctx.stroke();

            // Labels
            ctx.fillStyle = '#94a3b8';
            ctx.fillText((xMax * i / gridLines).toFixed(4), x - 20, this.height - p + 20);
            ctx.fillText((yMax * i / gridLines).toFixed(2), 10, y + 5);
        }

        // Axis labels
        ctx.fillStyle = '#f8fafc';
        ctx.font = '16px Inter';
        ctx.fillText(xLabel, this.width / 2 - 40, this.height - 10);
        ctx.save();
        ctx.translate(15, this.height / 2);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText(yLabel, 0, 0);
        ctx.restore();
    }

    drawProcessCurve(state1, state2, processType, xMin, xMax, yMin, yMax) {
        const ctx = this.ctx;
        const p = this.padding;

        ctx.strokeStyle = '#06b6d4';
        ctx.lineWidth = 3;
        ctx.beginPath();

        const numPoints = 50;

        for (let i = 0; i <= numPoints; i++) {
            const t = i / numPoints;
            let v, P;

            if (processType === 'constant-volume') {
                // Vertical line
                v = state1.v;
                P = state1.P + t * (state2.P - state1.P);
            } else if (processType === 'constant-pressure') {
                // Horizontal line
                P = state1.P;
                v = state1.v + t * (state2.v - state1.v);
            } else if (processType === 'isothermal') {
                // Hyperbola: PV = const
                v = state1.v + t * (state2.v - state1.v);
                P = (state1.P * state1.v) / v;
            } else if (processType === 'polytropic' || processType === 'adiabatic') {
                // Polytropic: PV^n = const
                v = state1.v + t * (state2.v - state1.v);
                const n = processType === 'adiabatic' ? 1.4 : 1.25;  // Approximate
                P = state1.P * Math.pow(state1.v / v, n);
            } else {
                // Linear interpolation as fallback
                v = state1.v + t * (state2.v - state1.v);
                P = state1.P + t * (state2.P - state1.P);
            }

            const x = p + (v - xMin) / (xMax - xMin) * (this.width - 2 * p);
            const y = this.height - p - (P - yMin) / (yMax - yMin) * (this.height - 2 * p);

            if (i === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        }

        ctx.stroke();
    }

    drawPoint(x, y, xMin, xMax, yMin, yMax, label, color) {
        const ctx = this.ctx;
        const p = this.padding;

        const px = p + (x - xMin) / (xMax - xMin) * (this.width - 2 * p);
        const py = this.height - p - (y - yMin) / (yMax - yMin) * (this.height - 2 * p);

        // Draw point
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(px, py, 8, 0, 2 * Math.PI);
        ctx.fill();

        // Draw outline
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();

        // Draw label
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 14px Inter';
        ctx.fillText(label, px + 12, py - 8);
    }

    drawTitle(title) {
        const ctx = this.ctx;
        ctx.fillStyle = '#f8fafc';
        ctx.font = 'bold 18px Inter';
        ctx.textAlign = 'center';
        ctx.fillText(title, this.width / 2, 30);
        ctx.textAlign = 'left';
    }

    getProcessName(processType) {
        const names = {
            'constant-volume': 'Constant Volume',
            'constant-pressure': 'Constant Pressure',
            'polytropic': 'Polytropic',
            'adiabatic': 'Adiabatic',
            'isothermal': 'Isothermal'
        };
        return names[processType] || processType;
    }
}

/**
 * T-s Diagram Plotter
 */
class TSDiagram {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.width = this.canvas.width;
        this.height = this.canvas.height;
        this.padding = 60;
    }

    clear() {
        this.ctx.clearRect(0, 0, this.width, this.height);
    }

    plot(state1, state2, processType, fluidName) {
        this.clear();

        const s1 = state1.s;
        const s2 = state2.s;
        const T1 = state1.T;
        const T2 = state2.T;

        // Determine axis ranges
        const sMin = Math.min(s1, s2) - Math.abs(s2 - s1) * 0.3;
        const sMax = Math.max(s1, s2) + Math.abs(s2 - s1) * 0.3;
        const TMin = Math.min(T1, T2) * 0.9;
        const TMax = Math.max(T1, T2) * 1.1;

        // Draw grid and axes
        this.drawAxes(sMin, sMax, TMin, TMax, 's (kJ/(kg·K))', 'T (K)');

        // Draw process curve
        this.drawProcessCurve(state1, state2, processType, sMin, sMax, TMin, TMax);

        // Draw state points
        this.drawPoint(s1, T1, sMin, sMax, TMin, TMax, '1', '#6366f1');
        this.drawPoint(s2, T2, sMin, sMax, TMin, TMax, '2', '#8b5cf6');

        // Draw title
        this.drawTitle(`T-s Diagram: ${this.getProcessName(processType)} (${fluidName})`);
    }

    drawAxes(xMin, xMax, yMin, yMax, xLabel, yLabel) {
        const ctx = this.ctx;
        const p = this.padding;

        // Set style
        ctx.strokeStyle = '#475569';
        ctx.fillStyle = '#cbd5e1';
        ctx.lineWidth = 2;
        ctx.font = '14px Inter';

        // Draw axes
        ctx.beginPath();
        ctx.moveTo(p, this.height - p);
        ctx.lineTo(this.width - p, this.height - p);
        ctx.moveTo(p, this.height - p);
        ctx.lineTo(p, p);
        ctx.stroke();

        // Draw grid
        ctx.strokeStyle = '#334155';
        ctx.lineWidth = 0.5;
        const gridLines = 5;

        for (let i = 1; i <= gridLines; i++) {
            const x = p + (this.width - 2 * p) * i / gridLines;
            const y = this.height - p - (this.height - 2 * p) * i / gridLines;

            ctx.beginPath();
            ctx.moveTo(x, this.height - p);
            ctx.lineTo(x, p);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(p, y);
            ctx.lineTo(this.width - p, y);
            ctx.stroke();

            // Labels
            ctx.fillStyle = '#94a3b8';
            const xVal = xMin + (xMax - xMin) * i / gridLines;
            const yVal = yMin + (yMax - yMin) * i / gridLines;
            ctx.fillText(xVal.toFixed(2), x - 20, this.height - p + 20);
            ctx.fillText(yVal.toFixed(1), 10, y + 5);
        }

        // Axis labels
        ctx.fillStyle = '#f8fafc';
        ctx.font = '16px Inter';
        ctx.fillText(xLabel, this.width / 2 - 60, this.height - 10);
        ctx.save();
        ctx.translate(15, this.height / 2);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText(yLabel, 0, 0);
        ctx.restore();
    }

    drawProcessCurve(state1, state2, processType, xMin, xMax, yMin, yMax) {
        const ctx = this.ctx;
        const p = this.padding;

        ctx.strokeStyle = '#10b981';
        ctx.lineWidth = 3;
        ctx.beginPath();

        const numPoints = 50;

        for (let i = 0; i <= numPoints; i++) {
            const t = i / numPoints;
            let s, T;

            if (processType === 'isothermal') {
                // Horizontal line (T = const)
                T = state1.T;
                s = state1.s + t * (state2.s - state1.s);
            } else if (processType === 'adiabatic') {
                // Vertical line (s = const, ideally)
                s = state1.s;
                T = state1.T + t * (state2.T - state1.T);
            } else {
                // Linear interpolation for other processes
                s = state1.s + t * (state2.s - state1.s);
                T = state1.T + t * (state2.T - state1.T);
            }

            const x = p + (s - xMin) / (xMax - xMin) * (this.width - 2 * p);
            const y = this.height - p - (T - yMin) / (yMax - yMin) * (this.height - 2 * p);

            if (i === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        }

        ctx.stroke();
    }

    drawPoint(x, y, xMin, xMax, yMin, yMax, label, color) {
        const ctx = this.ctx;
        const p = this.padding;

        const px = p + (x - xMin) / (xMax - xMin) * (this.width - 2 * p);
        const py = this.height - p - (y - yMin) / (yMax - yMin) * (this.height - 2 * p);

        // Draw point
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(px, py, 8, 0, 2 * Math.PI);
        ctx.fill();

        // Draw outline
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();

        // Draw label
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 14px Inter';
        ctx.fillText(label, px + 12, py - 8);
    }

    drawTitle(title) {
        const ctx = this.ctx;
        ctx.fillStyle = '#f8fafc';
        ctx.font = 'bold 18px Inter';
        ctx.textAlign = 'center';
        ctx.fillText(title, this.width / 2, 30);
        ctx.textAlign = 'left';
    }

    getProcessName(processType) {
        const names = {
            'constant-volume': 'Constant Volume',
            'constant-pressure': 'Constant Pressure',
            'polytropic': 'Polytropic',
            'adiabatic': 'Adiabatic/Isentropic',
            'isothermal': 'Isothermal'
        };
        return names[processType] || processType;
    }
}
