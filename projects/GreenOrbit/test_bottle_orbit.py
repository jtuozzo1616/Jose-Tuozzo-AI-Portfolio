import unittest
import numpy as np
import cv2
import bottle_orbit as b
class VisionTests(unittest.TestCase):
 def setUp(self): self.a=b.build_parser().parse_args([])
 def frame(self,x=130,y=40,w=55,h=150):
  im=np.zeros((240,320,3),np.uint8); cv2.rectangle(im,(x,y),(x+w,y+h),(0,200,0),-1); return im
 def test_green(self): self.assertIsNotNone(b.detect_green_bottle(self.frame(),self.a)[0])
 def test_blank(self): self.assertIsNone(b.detect_green_bottle(np.zeros((240,320,3),np.uint8),self.a)[0])
 def test_left(self): self.assertLess(b.detect_green_bottle(self.frame(x=40),self.a)[0].ex,0)
 def test_right(self): self.assertGreater(b.detect_green_bottle(self.frame(x=230),self.a)[0].ex,0)
 def test_confirmation(self):
  d=b.detect_green_bottle(self.frame(),self.a)[0]; c=b.Confirmer(); self.assertIsNone(c.update(d,1)); self.assertIs(d,c.update(d,1.1))
 def test_no_green(self):
  im=self.frame(); im[:]=(0,0,255); self.assertIsNone(b.detect_green_bottle(im,self.a)[0])
 def test_size(self):
  d=b.detect_green_bottle(self.frame(),self.a)[0]; self.assertGreater(d.size,0.5); self.assertLess(d.size,0.8)
 def test_defaults(self): self.assertEqual(self.a.orbit_bearing,75); self.assertEqual(self.a.target_size,.45)
if __name__=='__main__': unittest.main()
