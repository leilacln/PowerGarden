"""Reproduce report figures, validation evidence and mission examples.
Run after investigate.py. Requires the optional plotting dependencies.
"""
from dataclasses import asdict, replace
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import Inputs, solve, CP, R
from missions import evaluate
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'report'/'figures'; OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#304b48','text.color':'#304b48','axes.titleweight':'bold'})
colors=['#527768','#b77890','#cc9b51']
fig,axs=plt.subplots(3,2,figsize=(10,10),layout='constrained')
labels={'ratio':'Compressor pressure ratio','heat_kw':'Heater input (kW)','mass_flow':'Mass flow (kg/s)','eta_c':'Compressor efficiency','eta_t':'Turbine efficiency'}
ends={}
for ax,(key,label) in zip(axs.flat,labels.items()):
 df=pd.read_csv(ROOT/'results'/f'{key}_sweep.csv')
 ax.plot(df[key],df.net_kw,color=colors[0],lw=2)
 mask=~df.within_temperature_limit
 ax.scatter(df.loc[mask,key],df.loc[mask,'net_kw'],color=colors[1],s=12,label='T₃ > 1400 K',zorder=3)
 ax.axhline(0,color='#a9b7b2',lw=.8);ax.grid(alpha=.15)
 ax.set(xlabel=label,ylabel='Net output (kW)')
 if mask.any():ax.legend(fontsize=8)
 ends[key]={'first':df.iloc[0].to_dict(),'last':df.iloc[-1].to_dict()}
axs.flat[-1].axis('off');axs.flat[-1].text(.02,.95,'BASELINE / ONE INPUT VARIED\n\n100 kPa inlet and exhaust · 300 K inlet\n1 kg/s · pressure ratio 6 · 700 kW heat\nηc = 0.82 · ηt = 0.86 · 4% pressure loss\n\n100 points per investigation.\nPink markers exceed the rig temperature limit.\nCurves are steady states, not time histories.',va='top',linespacing=1.7,fontsize=10)
fig.savefig(OUT/'investigations.pdf',bbox_inches='tight');plt.close(fig)
a=solve(Inputs())
fig,axs=plt.subplots(1,2,figsize=(10,3.4),layout='constrained')
for ax,key,label,color in zip(axs,['P_kPa','T_K'],['Pressure (kPa)','Temperature (K)'],colors):
 ax.plot(range(1,5),[s[key] for s in a['states']],marker='o',color=color,lw=2);ax.set(xticks=range(1,5),xlabel='Station',ylabel=label);ax.grid(alpha=.2)
fig.savefig(OUT/'states.pdf',bbox_inches='tight');plt.close(fig)
results=[]
for rp in [1.2,3,6,10,16]:
 for eta in [.6,.8,1]:
  for heat in [0,200,700,1200]:results.append(solve(Inputs(ratio=rp,eta_c=eta,eta_t=eta,heat_kw=heat)))
ideal=solve(Inputs(ratio=2**(CP/R),eta_c=1,eta_t=1,pressure_loss=0,heat_kw=603))
benchmark=max(abs(s['T_K']-t) for s,t in zip(ideal['states'],[300,600,1200,600]))
scaled=solve(Inputs(mass_flow=2,heat_kw=1400))
mission_x={
 'Export power':Inputs(),
 'Efficient operation':Inputs(heat_kw=600,eta_c=.95,eta_t=.95),
 'Cool exhaust':Inputs(ratio=10,heat_kw=500,eta_t=.95),
 'Small heat budget':Inputs(heat_kw=450,eta_c=.95,eta_t=.95),
 'Share the shaft':Inputs(ratio=3,heat_kw=700,eta_c=.95,eta_t=.95),
 'Garden finale':Inputs(ratio=8,heat_kw=650,eta_c=.95,eta_t=.95),
}
missions={name:{'inputs':asdict(x),'result':solve(x),'checks':evaluate(name,solve(x))} for name,x in mission_x.items()}
assert all(all(ok for _,ok in m['checks']) for m in missions.values())
metrics={
 'grid_points':len(results),
 'grid_max_absolute_energy_kw':max(abs(v) for r in results for v in r['residuals_kw'].values()),
 'grid_max_normalized_energy':max(r['normalized_energy_residual'] for r in results),
 'grid_max_mass_kg_s':max(abs(r['mass_residual_kg_s']) for r in results),
 'ideal_max_temperature_error_K':benchmark,
 'scaling_net_error_kw':abs(scaled['net_kw']-2*a['net_kw']),
 'min_adiabatic_entropy_increase':min(r['states'][j]['s_relative_kJ_kgK']-r['states'][i]['s_relative_kJ_kgK'] for r in results for i,j in [(0,1),(2,3)]),
 'baseline_turbine_delta_ke_kw':Inputs().mass_flow*(a['turbine_flow']['outlet_velocity_m_s']**2-a['turbine_flow']['inlet_velocity_m_s']**2)/2000,
 'sweep_ends':ends,'missions':missions}
(ROOT/'results'/'report_validation.json').write_text(json.dumps(metrics,indent=2))
print(json.dumps({k:v for k,v in metrics.items() if k not in ['missions','sweep_ends']},indent=2))
for k,v in ends.items():print(k,'endpoints',[(round(v[q]['net_kw'],3),round(v[q]['t3_K'],2)) for q in ['first','last']])
for k,v in missions.items():print(k,[(q,round(v['result'][q],4)) for q in ['net_kw','efficiency']], 'T3',v['result']['states'][2]['T_K'],'T4',v['result']['states'][3]['T_K'])
