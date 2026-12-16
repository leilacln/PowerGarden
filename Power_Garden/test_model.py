"""Independent benchmark, physical limits, conservation, invalid inputs, missions."""
import unittest
from dataclasses import replace
from math import nan
from model import Inputs, solve, CP, R
from missions import evaluate, MISSIONS


class ModelChecks(unittest.TestCase):
    def test_independent_ideal_benchmark(self):
        # Choose rp so the ideal compressor doubles T. Heating doubles it again.
        # Expansion halves T: expected states 300, 600, 1200, 600 K.
        x=Inputs(ratio=2**(CP/R),eta_c=1,eta_t=1,pressure_loss=0,heat_kw=603)
        r=solve(x)
        for state,expected in zip(r['states'],[300,600,1200,600]):
            self.assertAlmostEqual(state['T_K'],expected,places=9)
        self.assertAlmostEqual(r['compressor_kw'],301.5,places=9)
        self.assertAlmostEqual(r['turbine_kw'],603,places=9)
        self.assertAlmostEqual(r['net_kw'],301.5,places=9)
        self.assertAlmostEqual(r['efficiency'],.5,places=12)

    def test_grid_conservation_and_second_law(self):
        for rp in [1.2,3,6,10,16]:
            for eta in [.6,.8,1]:
                for heat in [0,200,700,1200]:
                    r=solve(Inputs(ratio=rp,eta_c=eta,eta_t=eta,heat_kw=heat))
                    self.assertLess(r['normalized_energy_residual'],1e-12)
                    self.assertEqual(r['mass_residual_kg_s'],0)
                    s=r['states']
                    self.assertGreaterEqual(s[1]['s_relative_kJ_kgK']-s[0]['s_relative_kJ_kgK'],-1e-12)
                    self.assertGreaterEqual(s[3]['s_relative_kJ_kgK']-s[2]['s_relative_kJ_kgK'],-1e-12)

    def test_extensive_scaling(self):
        a=solve(Inputs())
        b=solve(Inputs(mass_flow=2,heat_kw=1400))
        self.assertAlmostEqual(b['net_kw'],2*a['net_kw'])
        for s,t in zip(a['states'],b['states']):
            self.assertAlmostEqual(s['T_K'],t['T_K'])

    def test_efficiency_improvement(self):
        a=solve(Inputs())
        self.assertGreater(solve(Inputs(eta_t=1))['net_kw'],a['net_kw'])
        self.assertGreater(solve(Inputs(eta_c=1))['net_kw'],a['net_kw'])

    def test_zero_heat_and_negative_net(self):
        r=solve(Inputs(heat_kw=0))
        self.assertIsNone(r['efficiency'])
        self.assertLess(r['net_kw'],0)

    def test_invalid_inputs(self):
        for changes in [dict(mass_flow=0),dict(eta_c=0),dict(eta_t=1.1),dict(pressure_loss=1),dict(p4=1000),dict(heat_kw=-1),dict(t1=nan)]:
            with self.assertRaises(ValueError):
                solve(replace(Inputs(),**changes))

    def test_all_missions_are_achievable(self):
        # One feasible point for each mission, found by a bounded parameter scan.
        for name in MISSIONS:
            feasible=any(all(ok for _,ok in evaluate(name,solve(Inputs(ratio=rp,heat_kw=q,eta_c=.95,eta_t=.95))))
                         for rp in [3,6,10,14] for q in [400,500,600,700,800])
            self.assertTrue(feasible,name)


if __name__=='__main__':
    unittest.main(verbosity=2)
