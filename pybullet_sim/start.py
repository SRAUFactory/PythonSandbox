import time

import pybullet as p

p.connect(p.GUI)  # 物理サーバーに接続する
time.sleep(5)     # 5秒間待機する
p.disconnect()    # 物理サーバーとの接続を切る
