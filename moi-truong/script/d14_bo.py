# -*- coding: utf-8 -*-
"""D14: nhân vật lâu đài qua Substance Painter. Năm bộ: NhaVua (người, tóc, long bào, kiếm), VuongMien (vương miện, đai, trâm), LinhGiap, LinhVai, Ngua (mỗi bộ một texture set 2048, slot M_LdHero<bộ>).
Thứ tự chạy (DVK_TAM = thư mục tạm):
  blender -P d14_goc.py -- <bộ> xuat [xem]    lưới gốc: người mẫu đứng nghỉ (vua: đã ngồi), áo quần chạy mô phỏng vải, UV riêng -> nguon/LauDai/LdHero_<bộ>.npz, <TAM>/<bộ>_low|high.fbx
  python d14_mat_na.py <bộ>                      nền và mặt nạ vùng -> <TAM>/kenh/
  <python của MCP> d14_spp.py <bộ> tao|lop|xuat  painter/LauDai_<bộ>.spp, textures/LauDai/T_LdHero<bộ>_*
  python d14_mat_na.py <bộ> sau                  ghi độ cao vào kênh A của BC (vật liệu dùng để viền máu)
  blender -P d06_nguoi.py -- [tên...]            dựng xác, vua từ npz: mọi xác chung UV; đổi dáng không phải vẽ lại
Lưới gốc: mỗi phần (Phan) có đỉnh gắn vào người MakeHuman theo tối đa 4 đỉnh nền nên đổi vóc dáng, tạo dáng đều không đổi UV."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from l13_bo import vn, fb, ss, khoa, DVK, MT, TAM
TS = lambda b: 'LdHero'+b
SPP = lambda b: MT+'painter/LauDai_%s.spp' % b
TEX = MT+'textures/LauDai/T_LdHero'
NGUON = MT+'nguon/LauDai/'
NPZ = lambda b: NGUON+'LdHero_%s.npz' % b
DA = lambda b: NGUON+'da_%s.jpg' % ('gia' if b == 'NhaVua' else 'linh')      # da MakeHuman (CC0), UV gốc
BO = ('NhaVua', 'VuongMien', 'LinhGiap', 'LinhVai', 'Ngua')

KIEM = 1.13      # độ cao chuôi kiếm trên mặt bệ ngai (m)
