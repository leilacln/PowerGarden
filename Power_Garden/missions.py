"""Six engineering missions. Targets and measured feedback share one definition."""
# (display label, result metric, inequality, threshold, unit)
TARGETS = {
    'Export power': [('Net power ≥ 100 kW','net_kw','min',100,'kW'),('Heat input ≤ 800 kW','heat_kw','max',800,'kW')],
    'Efficient operation': [('Net power ≥ 50 kW','net_kw','min',50,'kW'),('Efficiency ≥ 20%','efficiency_pct','min',20,'%')],
    'Cool exhaust': [('Net power ≥ 50 kW','net_kw','min',50,'kW'),('Exhaust ≤ 700 K','exhaust_K','max',700,'K')],
    'Small heat budget': [('Net power ≥ 80 kW','net_kw','min',80,'kW'),('Heat input ≤ 450 kW','heat_kw','max',450,'kW')],
    'Share the shaft': [('Net power ≥ 100 kW','net_kw','min',100,'kW'),('Compressor share ≤ 45%','back_work_pct','max',45,'%')],
    'Garden finale': [('Net power ≥ 220 kW','net_kw','min',220,'kW'),('Efficiency ≥ 35%','efficiency_pct','min',35,'%'),('Exhaust ≤ 700 K','exhaust_K','max',700,'K'),('Heat input ≤ 700 kW','heat_kw','max',700,'kW')],
}
MISSIONS = {
    'Export power':'Export at least 100 kW with no more than 800 kW heater input.',
    'Efficient operation':'Export at least 50 kW at a net-work/heat-input ratio of at least 20%.',
    'Cool exhaust':'Export at least 50 kW and keep exhaust at or below 700 K.',
    'Small heat budget':'Export at least 80 kW using no more than 450 kW heater input.',
    'Share the shaft':'Export at least 100 kW while the compressor uses no more than 45% of turbine output.',
    'Garden finale':'Export at least 220 kW at 35% efficiency, exhaust at most 700 K, and heater input at most 700 kW.',
}


def observations(name, result):
    """Values in exactly the same order as evaluate(), used after submission."""
    if name not in TARGETS:
        raise ValueError('Unknown mission: ' + str(name))
    efficiency=result['efficiency']
    back_work=result['back_work_ratio']
    metrics={**result, 'efficiency_pct':None if efficiency is None else 100*efficiency,
             'back_work_pct':None if back_work is None else 100*back_work,
             'exhaust_K':result['states'][3]['T_K']}
    return ([{'value':result['states'][2]['T_K'],'unit':'K'},
             {'value':result['normalized_energy_residual'],'unit':'normalized energy residual',
              'mass_residual_kg_s':result['mass_residual_kg_s']}]
            +[{'value':metrics[key],'unit':unit} for _,key,_,_,unit in TARGETS[name]])


def evaluate(name, result):
    """Each required target passes independently; undefined ratios fail."""
    observed=observations(name,result)
    base=[('Turbine inlet ≤ 1400 K',result['states'][2]['T_K']<=1400),
          ('Mass and energy balances close',abs(result['mass_residual_kg_s'])<1e-10 and result['normalized_energy_residual']<1e-10)]
    for (label,_,sense,target,_),measured in zip(TARGETS[name],observed[2:]):
        value=measured['value']
        base.append((label,value is not None and (value>=target if sense=='min' else value<=target)))
    return base
