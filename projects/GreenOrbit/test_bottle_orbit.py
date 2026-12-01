"""Offline synthetic tests; no physical hardware is activated."""
import unittest
import numpy as np
import cv2
import bottle_orbit as b

class VisionTests(unittest.TestCase):
    def setUp(self): self.args=b.build_parser().parse_args([])
    def frame(self,color=(0,255,0),rect=(140,55,181,185)):
        im=np.zeros((240,320,3),np.uint8); cv2.rectangle(im,rect[:2],rect[2:],color,-1); return im
    def detect(self,img): return b.detect_green_bottle(img,self.args)[0]
    def test_green(self): self.assertIsNotNone(self.detect(self.frame()))
    def test_red_rejected(self): self.assertIsNone(self.detect(self.frame((0,0,255))))
    def test_blank(self): self.assertIsNone(self.detect(np.zeros((240,320,3),np.uint8)))
    def test_horizontal_rejected(self): self.assertIsNone(self.detect(self.frame(rect=(60,170,260,195))))
    def test_left_right(self):
        self.assertLess(self.detect(self.frame(rect=(30,60,65,180))).ex,0)
        self.assertGreater(self.detect(self.frame(rect=(250,60,285,180))).ex,0)
    def test_size_proxy(self):
        self.assertGreater(self.detect(self.frame(rect=(140,40,181,200))).size,self.detect(self.frame(rect=(145,90,175,160))).size)
    def test_confirmation(self):
        d=self.detect(self.frame()); c=b.Confirmer(); self.assertIsNone(c.update(d,0)); self.assertIs(c.update(d,0.1),d)
    def test_loss_reset(self):
        d=self.detect(self.frame()); c=b.Confirmer(); c.update(d,0); c.update(d,0.1); c.update(None,1); self.assertIsNone(c.update(d,1.1))
    def test_annotation_dimensions(self):
        im=self.frame(); self.assertEqual(b.annotate(im,self.detect(im)).shape,im.shape)
    def test_defaults(self):
        self.assertEqual(self.args.orbit_bearing,75); self.assertEqual(self.args.target_size,0.45); self.assertEqual(self.args.max_minutes,10)

if __name__=='__main__': unittest.main(verbosity=2)
