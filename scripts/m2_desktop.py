"""Teste de integração de eventos Tk em um display de teste, sem input no host."""
import os
from pathlib import Path
import tempfile
import tkinter as tk

from m2_model import ROOT, BUILT, apply, check, connect, initialize, state


def simulate(folder):
    path = folder / "field.db"
    prefs = folder / "size.txt"
    db = initialize(path)
    root = tk.Tk()
    root.title("Estação de campo")
    label = tk.Label(root)
    label.pack(expand=True)
    buttons = {}

    def send(action):
        key = db.execute("SELECT count(*) FROM history").fetchone()[0]
        apply(db, str(key), action)
        label.config(text=f"Ponto {state(db)[0]}   XP {state(db)[-1]}")

    for key, action, title in (("m", "move", "Mover"), ("c", "collect", "Colher"),
                               ("t", "weave", "Tecer"), ("p", "build", "Montar")):
        button = tk.Button(root, text=f"{title} ({key})", command=lambda a=action: send(a))
        button.pack(side="left", expand=True, fill="x")
        root.bind(f"<KeyPress-{key}>", lambda event, a=action: send(a))
        buttons[action] = button

    def resize(size):
        root.geometry(size)
        root.update()
        check(f"{root.winfo_width()}x{root.winfo_height()}" == size)
        for button in buttons.values():
            check(button.winfo_width() >= button.winfo_reqwidth())
            check(button.winfo_y() + button.winfo_height() <= root.winfo_height())

    resize("800x450")
    root.focus_force()
    root.update()
    for i, (key, name) in enumerate([("m", None), (None, "collect"), ("t", None),
                                     (None, "move"), ("p", None)]):
        if i == 2:
            resize("1280x720")
        if key:
            root.event_generate(f"<KeyPress-{key}>")
        else:
            for event in ("<Enter>", "<ButtonPress-1>", "<ButtonRelease-1>"):
                buttons[name].event_generate(event, x=10, y=10)
        root.update()
        check(db.execute("SELECT count(*) FROM history").fetchone()[0] == i + 1)
    check(state(db) == BUILT)
    prefs.write_text(f"{root.winfo_width()}x{root.winfo_height()}")
    db.close()
    root.destroy()
    root = tk.Tk()
    root.geometry(prefs.read_text())
    root.update()
    db = connect(path)
    check((root.winfo_width(), root.winfo_height()) == (1280, 720))
    check(state(db) == BUILT)
    db.close()
    root.destroy()
    print("Tk", tk.TkVersion, "OK, 3 teclas, 2 cliques, 2 tamanhos, estado e tamanho restaurados")


if __name__ == "__main__":
    os.umask(0o077)
    work = ROOT / ".local/m2"
    work.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        simulate(Path(tmp))
