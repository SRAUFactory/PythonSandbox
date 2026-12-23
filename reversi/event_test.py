import tkinter

CELLSIZE = 48


# クリックイベントが発生したときに実行する関数
def canvas_click(event):
    xa = event.x
    ya = event.y
    xb = xa + CELLSIZE
    yb = ya + CELLSIZE
    # クリックした座標に四角形と円を描く
    canvas.create_rectangle(xa, ya, xb, yb, fill='Green', width=2)
    d = int(CELLSIZE / 10)
    canvas.create_oval(xa+d, ya+d, xb-d, yb-d, fill='White', width=2)


root = tkinter.Tk()
root.geometry("640x480")
canvas = tkinter.Canvas(root, width=640, height=480)
canvas.pack()

# クリックイベントが発生したときに実行する関数を登録
canvas.bind("<Button-1>", canvas_click)

root.mainloop()
