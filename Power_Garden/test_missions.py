"""Mission limits and feasible examples, independent of the visual theme."""
import unittest
from copy import deepcopy
from model import Inputs,solve
from missions import evaluate
class MissionLimits(unittest.TestCase):
 def test_infeasible_start(self):
  self.assertFalse(all(ok for _,ok in evaluate('Export power',solve(Inputs(heat_kw=300)))))
 def test_each_requirement_matters(self):
  valid=solve(Inputs())
  self.assertTrue(all(ok for _,ok in evaluate('Export power',valid)))
  for field,value in [('net_kw',99.99),('heat_kw',800.01),('mass_residual_kg_s',1e-5),('normalized_energy_residual',1e-5)]:
   altered=deepcopy(valid);altered[field]=value
   self.assertFalse(all(ok for _,ok in evaluate('Export power',altered)),field)
  altered=deepcopy(valid);altered['states'][2]['T_K']=1400.01
  self.assertFalse(all(ok for _,ok in evaluate('Export power',altered)))
 def test_new_missions_and_each_limit(self):
  solutions={
   'Small heat budget':Inputs(heat_kw=450,eta_c=.95,eta_t=.95),
   'Share the shaft':Inputs(ratio=3,heat_kw=700,eta_c=.95,eta_t=.95),
   'Garden finale':Inputs(ratio=8,heat_kw=650,eta_c=.95,eta_t=.95),
  }
  for name,x in solutions.items():
   result=solve(x)
   self.assertTrue(all(ok for _,ok in evaluate(name,result)),name)
  finale=solve(solutions['Garden finale'])
  for field,value in [('net_kw',219.99),('efficiency',.3499),('heat_kw',700.01)]:
   altered=deepcopy(finale);altered[field]=value
   self.assertFalse(all(ok for _,ok in evaluate('Garden finale',altered)),field)
  altered=deepcopy(finale);altered['states'][3]['T_K']=700.01
  self.assertFalse(all(ok for _,ok in evaluate('Garden finale',altered)))
  share=solve(solutions['Share the shaft']);share['back_work_ratio']=.4501
  self.assertFalse(all(ok for _,ok in evaluate('Share the shaft',share)))

 def test_unknown_mission_rejected(self):
  with self.assertRaises(ValueError):evaluate('Typo',solve(Inputs()))
if __name__=='__main__':unittest.main(verbosity=2)
