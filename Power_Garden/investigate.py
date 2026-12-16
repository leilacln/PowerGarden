"""Reproduce five baseline parameter investigations and quantitative validation."""
from dataclasses import replace
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import Inputs, solve

root=Path(__file__).resolve().parent/'results'
root.mkdir(exist_ok=True)
studies=[('ratio',np.linspace(1.2,16,100),'Compressor pressure ratio'),
         ('heat_kw',np.linspace(0,1200,100),'Heater input (kW)'),
         ('mass_flow',np.linspace(.5,5,100),'Mass flow (kg/s)'),
         ('eta_c',np.linspace(.6,1,100),'Compressor efficiency'),
         ('eta_t',np.linspace(.6,1,100),'Turbine efficiency')]
summary=[]
plt.style.use('seaborn-v0_8-whitegrid')
fig,axs=plt.subplots(3,2,figsize=(12,12),layout='constrained')
for ax,(key,values,label) in zip(axs.flat,studies):
    rows=[]
    for v in values:
        r=solve(replace(Inputs(),**{key:float(v)}))
        rows.append({key:v,'net_kw':r['net_kw'],'compressor_kw':r['compressor_kw'],
                     'turbine_kw':r['turbine_kw'],'heat_kw':r['heat_kw'],
                     'efficiency':r['efficiency'],'t3_K':r['states'][2]['T_K'],
                     't4_K':r['states'][3]['T_K'],
                     'within_temperature_limit':r['states'][2]['T_K']<=1400,
                     'energy_relative_residual':r['normalized_energy_residual']})
    df=pd.DataFrame(rows)
    df.to_csv(root/f'{key}_sweep.csv',index=False)
    ax.plot(df[key],df.net_kw,color='#147d92',linewidth=2)
    ax.axhline(0,color='black',linewidth=.7)
    invalid=df[~df.within_temperature_limit]
    ax.scatter(invalid[key],invalid.net_kw,s=8,color='#cd6237',label='Above 1400 K')
    ax.set(xlabel=label,ylabel='Net shaft output (kW)')
    if len(invalid): ax.legend()
    feasible=df[df.within_temperature_limit]
    best=feasible.loc[feasible.net_kw.idxmax()]
    summary.append({'investigation':key,'best_valid_net_kw':float(best.net_kw),
                    'parameter_at_best':float(best[key]),
                    'max_normalized_residual':float(df.energy_relative_residual.max())})
axs.flat[-1].axis('off')
axs.flat[-1].text(.05,.8,'Baseline: 100 kPa, 300 K, 1 kg/s\nPressure ratio 6; heat input 700 kW\nηc = 0.82; ηt = 0.86; heater ΔP = 4%\nExhaust pressure = 100 kPa\nEach panel varies only its named parameter.',fontsize=12,va='top')
fig.suptitle('Steady Flow Lab: five controlled investigations',fontsize=18)
fig.savefig(root/'five_investigations.png',dpi=160)
plt.close(fig)
(root/'study_summary.json').write_text(json.dumps(summary,indent=2))
(root/'baseline.json').write_text(json.dumps(solve(Inputs()),indent=2))
print(json.dumps(summary,indent=2))
