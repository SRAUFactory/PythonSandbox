import tkinter

CELLSIZE = 48  # 1マスのピクセル数
FONTSIZE = ("", 24)  # フォントサイズの設定
BOARDW = 8  # 盤の幅/高さ
OFSX = 2 * CELLSIZE  # 盤のオフセットX座標
OFSY = 1 * CELLSIZE  # 盤のオフセットY座標
TYPE_NONE = 255  # 石の種類:なし
TYPE_BLACK = 0  # 石の種類:黒
TYPE_WHITE = 1  # 石の種類:白

# 盤を管理する配列
board = bytearray(BOARDW * BOARDW)

colortbl = ["Black", "White"]  # カラーテーブル

vectable = [  # ベクトルテーブル
    ( 0, -1),  # 上
    ( 1, -1),  # 右上
    ( 1,  0),  # 右
    ( 1,  1),  # 右下
    ( 0,  1),  # 下
    (-1,  1),  # 左下
    (-1,  0),  # 左
    (-1, -1)   # 左上
]


# 盤に書き込み(座標, 石の種類)
def setpiece(pos, num):
    index = (pos[1] * BOARDW) + pos[0]
    board[index] = num


# 盤の読み込み(座標)
def getpiece(pos):
    index = (pos[1] * BOARDW) + pos[0]
    return board[index]


# 座標の移動(座標, ベクトル番号)
def moveposition(pos, vectol):
    x = pos[0] + vectable[vectol][0]
    y = pos[1] + vectable[vectol][1]
    return (x, y)


# 探索(座標, ベクトルテーブルの番号, 石の種類)
def search(pos, vectol, num):
    piece = 0  # 石の数
    while True:
        pos = moveposition(pos, vectol)
        if isinside(pos) == False:
            return 0  # 盤の外へ出た場合は無効
        if getpiece(pos) == TYPE_NONE:
            return 0  # 数えられない場合は無効
        if getpiece(pos) == num:
            break  # 目的の石を検出した場合は終了
        piece += 1  # 途中の石を数える
    return piece


# 指定座標の範囲チェック(座標)
def isinside(pos):
    if pos[0] < 0 or pos[0] >= 8:
        return False  # 範囲外
    if pos[1] < 0 or pos[1] >= 8:
        return False  # 範囲外
    return True  # 範囲内


# 石/盤を描画(座標, 石の種類)
def drawpiece(pos, num):
    xa = pos[0] * CELLSIZE + OFSX
    ya = pos[1] * CELLSIZE + OFSY
    xb = xa + CELLSIZE
    yb = ya + CELLSIZE
    canvas.create_rectangle(xa, ya, xb, yb, fill='Green', width=2)
    if num == TYPE_NONE:
        return
    d = int(CELLSIZE / 10)
    canvas.create_oval(xa+d, ya+d, xb-d, yb-d, fill=colortbl[num], width=2)


root = tkinter.Tk()
root.geometry("576x480")
canvas = tkinter.Canvas(root, width=576, height=480)
canvas.pack()

for y in range(BOARDW):
    for x in range(BOARDW):
        setpiece((x, y), TYPE_NONE)

setpiece((3, 3), TYPE_BLACK)  # 黒石
setpiece((4, 3), TYPE_WHITE)  # 白石
setpiece((5, 3), TYPE_WHITE)  # 白石
setpiece((6, 3), TYPE_BLACK)  # 黒石

for y in range(BOARDW):
    for x in range(BOARDW):
        # 石を表示
        drawpiece((x, y), getpiece((x, y)))

piece = search((3, 3), 2, TYPE_BLACK)  # 右方向に探索
msg = "Result:" + str(piece)
canvas.create_text(288, 456, text=msg, font=FONTSIZE)

root.mainloop()
