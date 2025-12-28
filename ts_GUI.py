import tkinter
class ts_GUI(tkinter.Frame):
    def __init__(ts_Frame, master=None):
        super().__init__(master)
        ts_Frame.pack()
        ts_Frame.createWidgets()
    def createWidgets(ts_Frame):
        ts_Frame.nameEntry = tkinter.Entry(ts_Frame)
        ts_Frame.nameEntry.pack()
        ts_Frame.name = tkinter.StringVar()
        ts_Frame.name.set("Ihr Name...")
        ts_Frame.nameEntry["textvariable"] = ts_Frame.name
        ts_Frame.ok = tkinter.Button(ts_Frame)
        ts_Frame.ok["text"] = "Ok"
        ts_Frame.ok["command"] = ts_Frame.quit
        ts_Frame.ok.pack(side="right")
        ts_Frame.rev = tkinter.Button(ts_Frame)
        ts_Frame.rev["text"] = "Umdrehen"
        ts_Frame.rev["command"] = ts_Frame.onReverse
        ts_Frame.rev.pack(side="left")
    def onReverse(ts_Frame):
        ts_Frame.name.set(ts_Frame.name.get()[::-1])

root = tkinter.Tk()
app = ts_GUI(root)
app.mainloop()
