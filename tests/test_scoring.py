import unittest

from scoring.apex import (
    get_placement_points,
    calculate_apex_score
)


class TestApexScoring(unittest.TestCase):

    def test_all_placements(self):

        expected = [
            12, 9, 7, 5, 4,
            3, 3, 2, 2, 2,
            1, 1, 1, 1, 1,
            0, 0, 0, 0, 0
        ]

        for placement, points in enumerate(expected, start=1):

            with self.subTest(placement=placement):
                self.assertEqual(
                    get_placement_points(placement),
                    points
                )

    def test_calculate_score(self):

        self.assertEqual(calculate_apex_score(1, 8), 20)
        self.assertEqual(calculate_apex_score(3, 6), 13)
        self.assertEqual(calculate_apex_score(5, 10), 14)

    def test_zero_score(self):

        self.assertEqual(calculate_apex_score(20, 0), 0)

    def test_invalid_placements(self):

        for placement in [0, -1, 21, "1", 1.5, True]:

            with self.subTest(placement=placement):

                with self.assertRaises(ValueError):
                    calculate_apex_score(placement, 5)

    def test_invalid_kills(self):

        for kills in [-1, "5", 2.5, None, True]:

            with self.subTest(kills=kills):

                with self.assertRaises(ValueError):
                    calculate_apex_score(1, kills)


if __name__ == "__main__":
    unittest.main()