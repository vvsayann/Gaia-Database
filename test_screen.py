import unittest
from screen_wide import screen,passes,separation,components

class ScreenTests(unittest.TestCase):
    def setUp(self):
        self.host=dict(source_id='123',ra_orbit=359.999,dec_orbit=0,parallax_orbit=10,
                       parallax_error_orbit=.1,pmra_orbit=30,pmdec_orbit=10,
                       pmra_error_orbit=.1,pmdec_error_orbit=.1)
        self.star=dict(source_id='456',parallax=10,parallax_error=.1,pmra=30,
                       pmdec=10,pmra_error=.1,pmdec_error=.1,phot_g_mean_mag=16,ruwe=1)

    def test_wrap(self):
        self.assertAlmostEqual(separation(self.host,.001,0),7.2)

    def test_motion(self):
        r=screen(self.host,self.star,7)
        self.assertEqual(r['au'],700)
        self.assertTrue(passes(r))
        self.star['pmra']=50
        self.assertFalse(passes(screen(self.host,self.star,7)))

    def test_parallax_boundary(self):
        self.star['parallax']=10.6
        self.assertTrue(passes(screen(self.host,self.star,3.99)))
        self.assertFalse(passes(screen(self.host,self.star,4)))

    def test_shared_component(self):
        self.assertEqual(components([('a','b'),('c','d'),('b','c')]),1)
