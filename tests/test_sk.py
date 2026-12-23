"""Skeleton primitives in src/sk.py."""
import math
import os
import sys
import unittest

# src/ is not a package: build.py is run as a script and imports its sibling modules (sk, latin, marks …)
# directly, so the tests put src/ on sys.path the same way
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from sk import arc, bbox, bez, dot, move, scale, seq


def close(a, b, tol=1e-9):
    return abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol


class ArcTest(unittest.TestCase):
    def test_default_point_count(self):
        # one segment per 9 degrees, at least 6
        self.assertEqual(len(arc(0, 0, 100, 100, 0, 90)), 11)
        self.assertEqual(len(arc(0, 0, 100, 100, 0, 360)), 41)
        self.assertEqual(len(arc(0, 0, 100, 100, 0, 10)), 7)
        self.assertEqual(len(arc(0, 0, 100, 100, 90, -90)), 21)

    def test_explicit_point_count(self):
        self.assertEqual(len(arc(0, 0, 100, 100, 0, 90, n=4)), 5)

    def test_endpoints_and_direction(self):
        pts = arc(10, 20, 100, 50, 0, 90)
        self.assertTrue(close(pts[0], (110, 20)))
        self.assertTrue(close(pts[-1], (10, 70)))
        # counter-clockwise from 0 to 90 degrees: x falls, y rises
        self.assertTrue(all(b[0] <= a[0] and b[1] >= a[1] for a, b in zip(pts, pts[1:])))

    def test_points_lie_on_the_ellipse(self):
        for x, y in arc(250, 300, 200, 100, 30, 300):
            self.assertAlmostEqual(((x - 250) / 200) ** 2 + ((y - 300) / 100) ** 2, 1.0)


class BezTest(unittest.TestCase):
    def test_point_count_and_endpoints(self):
        pts = bez((0, 0), (0, 100), (100, 100), (100, 0))
        self.assertEqual(len(pts), 19)
        self.assertTrue(close(pts[0], (0, 0)))
        self.assertTrue(close(pts[-1], (100, 0)))
        self.assertEqual(len(bez((0, 0), (1, 1), (2, 2), (3, 3), n=5)), 6)

    def test_symmetric_curve_midpoint(self):
        pts = bez((0, 0), (0, 100), (100, 100), (100, 0), n=2)
        self.assertTrue(close(pts[1], (50, 75)))

    def test_straight_control_points_give_a_line(self):
        for x, y in bez((0, 0), (10, 20), (20, 40), (30, 60)):
            self.assertAlmostEqual(y, 2 * x)


class SeqTest(unittest.TestCase):
    def test_joins_lists_and_single_points(self):
        self.assertEqual(seq([(0, 0), (10, 0)], (10, 10), [(20, 10)]), [(0, 0), (10, 0), (10, 10), (20, 10)])

    def test_drops_duplicate_joints(self):
        # the end of one piece and the start of the next (closer than 0.5) appear only once
        self.assertEqual(seq([(0, 0), (10, 0)], [(10.2, 0), (20, 0)]), [(0, 0), (10, 0), (20, 0)])
        self.assertEqual(seq([(0, 0), (10, 0)], [(11, 0)]), [(0, 0), (10, 0), (11, 0)])

    def test_empty(self):
        self.assertEqual(seq(), [])
        self.assertEqual(seq([], [(1, 2)]), [(1, 2)])


class TransformTest(unittest.TestCase):
    STROKES = [[(0, 0), (100, 50)], [(10, -20)]]

    def test_dot_is_a_tiny_stroke(self):
        d = dot(150, 665)
        self.assertEqual(len(d), 2)
        self.assertEqual(d[0], (150, 665))
        self.assertLess(math.dist(d[0], d[1]), 3)

    def test_move(self):
        self.assertEqual(move(self.STROKES, 5, -5), [[(5, -5), (105, 45)], [(15, -25)]])
        self.assertEqual(move(self.STROKES), self.STROKES)
        self.assertEqual(self.STROKES, [[(0, 0), (100, 50)], [(10, -20)]])  # the input is not modified

    def test_scale(self):
        self.assertEqual(scale(self.STROKES, 2), [[(0, 0), (200, 100)], [(20, -40)]])
        self.assertEqual(scale(self.STROKES, 2, 0.5), [[(0, 0), (200, 25)], [(20, -10)]])
        # around an origin: the origin stays where it is
        self.assertEqual(scale([[(250, 300), (350, 400)]], 1.3, 1.3, 250, 300), [[(250, 300), (380, 430)]])

    def test_bbox(self):
        self.assertEqual(bbox(self.STROKES), (0, -20, 100, 50))
        self.assertEqual(bbox(move(self.STROKES, 10, 10)), (10, -10, 110, 60))


if __name__ == '__main__':
    unittest.main()
