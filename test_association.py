import math
import unittest
from association import upper95, local_background, motion_check
from audit_counts import read,edge

class AssociationTests(unittest.TestCase):
    def test_poisson(self):
        self.assertAlmostEqual(upper95(0),-math.log(.05))
        self.assertAlmostEqual(upper95(1),4.7438645,places=6)
        self.assertGreater(upper95(0,.025),upper95(0))

    def test_annular_exposure(self):
        mean,upper,_=local_background({},3,[({},10,[])],[0],1)
        self.assertEqual(mean,0)
        self.assertAlmostEqual(upper,1-.05**.05)

    def test_component_order(self):
        model=dict(solution_type='ResolvedPairLinear',source_id='a',pmra_primary=1,
                   pmdec_primary=2,pmra_diff=3,pmdec_diff=4)
        self.assertEqual(motion_check(dict(source_id='a'),dict(pmra=4,pmdec=6),model),0)
        self.assertEqual(motion_check(dict(source_id='b'),dict(pmra=1,pmdec=2),model),0)
        model['solution_type']='DiverseJerk'
        self.assertEqual(motion_check(dict(source_id='a'),{},model),'')

    def test_shortlist(self):
        audit=read('association_audit')
        veto={edge(r['host'],r['other']) for r in read('optical_validation')}
        self.assertFalse(veto & {edge(r['host'],r['other']) for r in audit})
        selected=read('association_shortlist')
        self.assertEqual(len(selected),len({r['host'] for r in selected}))
        self.assertEqual({r['host'] for r in selected},{r['host'] for r in audit if r['shortlist']=='True'})
        for r in selected:
            self.assertTrue(r['primary']==r['kinematic']==r['ruwe_ok']=='True')
            self.assertLess(float(r['field_upper_50']),.01)
            self.assertLess(float(r['min_mass_solar']),2)
            self.assertEqual(float(r['au']),min(float(g['au']) for g in audit if g['host']==r['host'] and g['shortlist']=='True'))
