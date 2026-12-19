import unittest

import torch

from wave_image import load_model


class TestWave(unittest.TestCase):
    @torch.inference_mode()
    def test_recurrence(self):
        torch.manual_seed(7)
        model = load_model("cpu")
        self.assertEqual(sum(p.numel() for p in model.parameters()), 901326)
        x = torch.rand(1, 3, 35, 57)
        for scale in (2, 4):
            first, h = model(x, scale=scale)
            second, _ = model(x, h, scale=scale)
            self.assertEqual(second.shape, (1, 3, 35*scale, 57*scale))
            self.assertTrue(torch.isfinite(second).all())
            self.assertFalse(torch.equal(first, second))
            torch.testing.assert_close(first, model(x, None, scale=scale)[0])
        with self.assertRaises(ValueError):
            model(x, scale=3)


if __name__ == "__main__":
    unittest.main()
