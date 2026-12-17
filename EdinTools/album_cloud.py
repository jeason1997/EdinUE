"""把原工程的可见天空线性 HDR 压成对数颜色，保留全景的原始方向。"""
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parents[1]
a=cv2.imread(str(root/'CloudCover.hdr'),-1)
assert a is not None
assert cv2.imwrite(str(root/'Work/World/CloudField.png'),np.clip(np.log2(1+a)*85,0,255).round().astype('uint8'))
