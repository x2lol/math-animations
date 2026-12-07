import unittest
import numpy as np
from geometry import koch_polygon, radius, boundary_example


class GeometryTests(unittest.TestCase):
    def test_koch_segment_count_and_length(self):
        initial = np.linalg.norm(koch_polygon(0)[1] - koch_polygon(0)[0])
        for stage in range(6):
            points = koch_polygon(stage)
            lengths = np.linalg.norm(np.roll(points, -1, axis=0) - points, axis=1)
            self.assertEqual(len(points), 3 * 4 ** stage)
            np.testing.assert_allclose(lengths, initial / 3 ** stage)
            self.assertAlmostEqual(lengths.sum(), 3 * initial * (4 / 3) ** stage)

    def test_boundary_examples_obey_the_proof(self):
        self.assertGreater(np.min(radius(np.linspace(0, 2 * np.pi, 1000))), 0)
        for span, rad in [(0.24, 0.7), (0.14, 0.43), (0.08, 0.26)]:
            d = boundary_example(span, rad)
            self.assertLess(np.max(np.linalg.norm(d['short'] - d['x'], axis=1)), rad)
            self.assertGreater(np.linalg.norm(d['x'] - d['y']), 0)
            self.assertLess(np.linalg.norm(d['x'] - d['y']), rad)
            # This positive radial curve has a unique intersection with each radial segment.
            fraction = (1 - 0.32) / (1.50 - 0.32)
            np.testing.assert_allclose(d['a'] + fraction * (d['b'] - d['a']), d['y'])
            route=d['route']
            relative=route-np.array([0,-.15,0])
            angles=np.arctan2(relative[:,1],relative[:,0])
            sides=np.linalg.norm(relative,axis=1)/radius(angles)-1
            self.assertEqual(np.count_nonzero(sides[:-1]*sides[1:]<0),1)
            crossing=np.argmin(np.abs(sides))
            self.assertLess(abs(angles[crossing]-.65),span)
            self.assertLess(0.65 - span, 0.65 - 0.4 * span)
            self.assertLess(0.65 - 0.4 * span, 0.65 + span)



class PrerequisiteTests(unittest.TestCase):
    def test_based_sphere_contraction(self):
        from geometry import sphere_loop
        for s in np.linspace(0, 1, 21):
            pts = np.array([sphere_loop(s,t) for t in np.linspace(0,2*np.pi,101)])
            np.testing.assert_allclose(np.linalg.norm(pts,axis=1),1,atol=1e-12)
            np.testing.assert_allclose(pts[0],[1,0,0],atol=1e-12)
            np.testing.assert_allclose(pts[-1],[1,0,0],atol=1e-12)
        np.testing.assert_allclose(pts,np.tile([1,0,0],(101,1)),atol=1e-12)

    def test_projection_retraction_and_winding(self):
        from geometry import stereographic,inverse_stereographic,retract,winding,curve_points,CENTER
        for u,v in [(0,0),(1,2),(-3,.4)]:
            d=1+u*u+v*v
            p=np.array([2*u/d,2*v/d,(u*u+v*v-1)/d])
            np.testing.assert_allclose(stereographic(p),[u,v,0],atol=1e-12)
            np.testing.assert_allclose(inverse_stereographic([u,v,0]),p,atol=1e-12)
        pts=np.array([[.2,.3,0],[2,3,0],[-1,0,0]])
        np.testing.assert_allclose(retract(pts,0),pts)
        np.testing.assert_allclose(np.linalg.norm(retract(pts,1),axis=1),1)
        for s in np.linspace(0,1,11):
            self.assertTrue(np.all(np.linalg.norm(retract(pts,s),axis=1)>0))
            np.testing.assert_allclose(retract(np.array([0,1,0]),s),[0,1,0])
        self.assertAlmostEqual(winding(curve_points(),CENTER),1)
        self.assertAlmostEqual(winding(curve_points(),CENTER+[4,0,0]),0)
        with self.assertRaises(ValueError): stereographic([0,0,1])
        with self.assertRaises(ValueError): retract([0,0,0],.5)

class MotivationTests(unittest.TestCase):
    def test_polygons_have_no_crossings_or_retraced_edges(self):
        from geometry import jagged_polygon, osgood_polygon
        def cross(a,b): return a[...,0]*b[...,1]-a[...,1]*b[...,0]
        for points in [jagged_polygon()]+[osgood_polygon(n) for n in range(5)]:
            starts=points[:,:2]; ends=np.roll(starts,-1,axis=0)
            self.assertTrue(np.all(np.linalg.norm(ends-starts,axis=1)>1e-9))
            for i,(a,b) in enumerate(zip(starts,ends)):
                js=np.arange(i+2,len(starts))
                if i==0: js=js[js!=len(starts)-1]
                c,d=starts[js],ends[js]
                overlap=np.all(np.maximum(np.minimum(a,b),np.minimum(c,d)) <= np.minimum(np.maximum(a,b),np.maximum(c,d))+1e-12,axis=1)
                intersects=(cross(b-a,c-a)*cross(b-a,d-a)<=1e-12)&(cross(d-c,a-c)*cross(d-c,b-c)<=1e-12)&overlap
                self.assertFalse(np.any(intersects),f'Crossing at edge {i}')

    def test_osgood_retains_positive_area_and_fixed_endpoints(self):
        from geometry import osgood_polygon
        for n in range(5):
            points=osgood_polygon(n)
            np.testing.assert_allclose(points[0],[0,0,0])
            np.testing.assert_allclose(points[-4],[1,1,0])
            retained=np.prod([(1-1/(k+3)**2)**2 for k in range(n)])
            self.assertAlmostEqual(retained,(2*(n+3)/(3*(n+2)))**2)
            self.assertGreater(retained,4/9)


if __name__ == '__main__':
    unittest.main()
