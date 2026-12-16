"""Steady-flow air rig. Units: kPa, K, kg/s, kJ/kg, kW.

Calorically perfect air; no fuel mass addition. The heater represents an
external heat exchanger, not a combustor. Each control change solves a new
steady operating point; there is no transient storage model.
"""
from dataclasses import dataclass, asdict
from math import isfinite, log

CP = 1.005  # kJ/(kg K)
R = 0.287  # kJ/(kg K)
GAMMA = CP / (CP - R)
TURBINE_FLOW_AREA = 0.10  # m^2 at each turbine station, assumed for velocity display


@dataclass(frozen=True)
class Inputs:
    p1: float = 100.0
    t1: float = 300.0
    ratio: float = 6.0
    mass_flow: float = 1.0
    eta_c: float = 0.82
    eta_t: float = 0.86
    heat_kw: float = 700.0
    pressure_loss: float = 0.04
    p4: float = 100.0


def solve(x: Inputs):
    """Return states, shaft/heat rates, entropy changes and balance residuals."""
    if not all(isfinite(v) for v in asdict(x).values()):
        raise ValueError('All inputs must be finite.')
    if min(x.p1, x.t1, x.p4, x.mass_flow) <= 0:
        raise ValueError('Pressures, inlet temperature and mass flow must be positive.')
    if x.ratio < 1 or not (0 < x.eta_c <= 1 and 0 < x.eta_t <= 1):
        raise ValueError('Pressure ratio must be at least 1; efficiencies must be in (0, 1].')
    if not 0 <= x.pressure_loss < 1 or x.heat_kw < 0:
        raise ValueError('Heater pressure loss must be in [0, 1); heat input cannot be negative.')
    a = R / CP
    p2 = x.p1 * x.ratio
    p3 = p2 * (1 - x.pressure_loss)
    if p3 <= x.p4:
        raise ValueError('Turbine inlet pressure must exceed exhaust pressure. Increase compressor ratio or reduce heater pressure loss/exhaust pressure.')
    t2s = x.t1 * x.ratio**a
    t2 = x.t1 + (t2s - x.t1) / x.eta_c
    t3 = t2 + x.heat_kw / (x.mass_flow * CP)
    t4s = t3 * (x.p4 / p3)**a
    t4 = t3 - x.eta_t * (t3 - t4s)
    wc = x.mass_flow * CP * (t2 - x.t1)
    wt = x.mass_flow * CP * (t3 - t4)
    net = wt - wc
    temperatures = [x.t1, t2, t3, t4]
    pressures = [x.p1, p2, p3, x.p4]
    states = [dict(state=i+1, location=loc, T_K=t, P_kPa=p,
                   h_kJ_kg=CP*t, s_relative_kJ_kgK=CP*log(t/x.t1)-R*log(p/x.p1),
                   v_m3_kg=R*t/p, mass_flow_kg_s=x.mass_flow)
              for i, (loc,t,p) in enumerate(zip(
                  ['Inlet','Compressor outlet','Heater outlet','Exhaust'], temperatures, pressures))]
    residuals = {
        'Compressor': wc-x.mass_flow*CP*(t2-x.t1),
        'Heater': x.heat_kw-x.mass_flow*CP*(t3-t2),
        'Turbine': wt-x.mass_flow*CP*(t3-t4),
        'Overall': x.heat_kw-net-x.mass_flow*CP*(t4-x.t1),
    }
    warnings = []
    if t3 > 1400:
        warnings.append('Turbine inlet exceeds the 1400 K rig limit. Reduce heat or increase mass flow.')
    if max(temperatures) > 700:
        warnings.append('Constant specific heats are an instructional approximation, with increasing error at high temperature.')
    if net <= 0:
        warnings.append('Net shaft power is nonpositive: this operating point requires external shaft power.')
    return dict(states=states, compressor_kw=wc, turbine_kw=wt, net_kw=net,
                turbine_flow=dict(area_m2=TURBINE_FLOW_AREA,
                    inlet_velocity_m_s=x.mass_flow*states[2]['v_m3_kg']/TURBINE_FLOW_AREA,
                    outlet_velocity_m_s=x.mass_flow*states[3]['v_m3_kg']/TURBINE_FLOW_AREA),
                heat_kw=x.heat_kw, exhaust_kw=x.mass_flow*CP*(t4-x.t1),
                efficiency=net/x.heat_kw if x.heat_kw > 0 else None,
                back_work_ratio=wc/wt if wt else None,
                residuals_kw=residuals, mass_residual_kg_s=0.0,
                normalized_energy_residual=max(abs(v) for v in residuals.values())/
                max(1.0,x.heat_kw,wc,wt), warnings=warnings)
