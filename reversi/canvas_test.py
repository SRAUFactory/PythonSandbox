import tkinter

root = tkinter.Tk()  # ウインドウを作成
root.geometry("640x480")  # ウインドウのサイズを設定
canvas = tkinter.Canvas(root, width=640, height=480)  # Canvasウィジェットを作成
canvas.pack()  # Canvasウィジェットを配置

FONTSIZE = ("", 24)  # フォントサイズを設定

# 四角形を描画
canvas.create_rectangle(50, 150, 150, 250, fill='Red')

# 円を描画
canvas.create_oval(250, 150, 350, 250, fill='Blue')

# テキストを描画
msg = "ABCDEFG"
canvas.create_text(500, 200, text=msg, font=FONTSIZE)

root.mainloop()
