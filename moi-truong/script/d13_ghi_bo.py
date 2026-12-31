# -*- coding: utf-8 -*-
"""Ghi fbx/LauDaiHero/bo.json {bộ: [lưới]} từ d13_bo.BO, vì Python của Unreal không có numpy nên không đọc thẳng d13_bo được."""
import os, sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import d13_bo as B
json.dump(B.BO, open(B.FBX+'bo.json', 'w', encoding='utf-8'), indent=1); print(len(B.BO), 'bo')
