# Made by Nathan Hutnik 2026

import tkinter as tk
import math
from pathlib import Path
import random
import time
import okna

stavy = ["idle", "working", "sleeping", "holding", "eating", "playing", "walk_left", "walk_right", "jump_left","jump_right"]
Velikost = 128
Pruhlena = "magenta"


okno = tk.Tk()
okno.overrideredirect(True)
okno.attributes("-topmost", True)
okno.attributes("-transparentcolor", Pruhlena)

x = 200
y = okno.winfo_screenheight() - Velikost - 50
okno.geometry(f"{Velikost}x{Velikost}+{x}+{y}")

platno = tk.Canvas (okno, width=Velikost, height=Velikost, bg=Pruhlena, highlightthickness=0)
platno.pack()

slozka = Path(__file__).parent / "obrazky"
barvy = {"idle": "green", "working": "blue", "sleeping": "gray", "holding": "orange", "eating": "red"}

def nacti(nazev):
    soubory = sorted(slozka.glob(f"{nazev}_*.png"))
    snimky = [tk.PhotoImage(file=str(s)).zoom(4) for s in soubory]
    if not snimky:
        ctverec = tk.PhotoImage(width=Velikost, height=Velikost)
        ctverec.put(barvy.get(nazev, "purple"), to=(20,20,108,108))
        snimky= [ctverec]
    return snimky

animace = {nazev: nacti(nazev) for nazev in stavy}
stav = "idle"
snimek = 0
obrazek = platno.create_image(0,0, anchor="nw", image = animace[stav][0])

def animuj():
    global snimek
    snimky = animace[stav]
    snimek = (snimek + 1) % len(snimky)
    platno.itemconfig(obrazek, image=snimky[snimek])
    okno.after(120 if stav.startswith(("walk","jump")) else 300, animuj)

animuj()

platno.bind("<Button-3>", lambda udalost: okno.destroy())

MENU= 300
menu = None
tazeni = False
posun_x = posun_y = 0
stav_predtim = "idle"
PANEL = 100
kruh = None
rezim = "prace"
zdravi = 100
casy = {"prace": 0, "pauza": 0, "jidlo": 0}
animace_rezimu = {"prace": "working", "pauza": "sleeping", "jidlo": "eating"}

zmena = {"prace": -100 / (120 * 60), "pauza": 100 / (15 * 60), "jidlo": 100 / (30 * 60)}

slozka_ui = Path(__file__).parent / "ui"

def nacti_ui(nazev):
    soubor = slozka_ui / f"{nazev}.png"
    return tk.PhotoImage(file=str(soubor)) if soubor.exists() else None

ui = {n: nacti_ui(n) for n in ["panel", "pauza", "stop_pauza","jidlo", "stop_jidlo","konec","nova_police","police","povaha_klidna", "povaha_stredni", "povaha_hrava"]}

def prepni(novy):
    global rezim
    rezim = "prace" if rezim == novy else novy
    zmen_stav(animace_rezimu[rezim])

def tlacitka():
    return [
        ("stop_pauza" if rezim == "pauza" else "pauza", lambda: prepni("pauza")),
        ("stop_jidlo" if rezim == "jidlo" else "jidlo", lambda: prepni("jidlo")),
        (f"povaha_{povaha}", zmen_povahu),
        ("nova_police", pridej_polici),
        ("konec", okno.destroy),
    ]

def format_casu(s):
    return f"{s // 3600}:{s % 3600 // 60:02}:{s % 60:02}"

def prekresli():
    if not menu:
        return
    kruh.coords("zdravi", 40, MENU + 16 , 40 + 2.4 * zdravi, MENU + 32)
    for nazev in casy:
        kruh.itemconfig(f"cas_{nazev}", text=format_casu(casy[nazev]))

def tik():
    global zdravi
    casy[rezim] += 1
    zdravi = max(0, min(100, zdravi + zmena[rezim]))
    prekresli()
    okno.after(1000, tik)


def zmen_stav(novy):
    global stav, snimek
    stav = novy
    snimek = 0



# kolecko

def zavri_menu():
    global menu
    if menu:
        menu.destroy()
        menu = None

def vyber(funkce):
    zavri_menu()
    funkce()

def otevri_menu():
    global menu, kruh
    okraj = (MENU - Velikost) // 2 
    x =  okno.winfo_x()
    dole = okno.winfo_screenheight() - Velikost - okraj - PANEL
    y = max(okraj, min(okno.winfo_y(), dole))
    okno.geometry(f"+{x}+{y}")

    menu = tk.Toplevel(okno)
    menu.overrideredirect(True)
    menu.attributes("-topmost", True)
    menu.attributes("-transparentcolor", Pruhlena)
    menu.geometry(f"{MENU}x{MENU + PANEL}+{x - okraj}+{y - okraj}")
    kruh = tk.Canvas(menu, width=MENU, height=MENU + PANEL, bg=Pruhlena, highlightthickness=0)
    kruh.pack()

    seznam = tlacitka()
    for i, (nazev, funkce) in enumerate(seznam):
        uhel = 2 * math.pi * i / len(seznam) - math.pi /2
        bx = MENU / 2 + 110 * math.cos(uhel)
        by = MENU / 2 + 110 * math.sin(uhel)
        tag = f"tlacitko{i}"
        if ui[nazev]:
            kruh.create_image(bx, by, image=ui[nazev], tags=tag)
        else:
            kruh.create_oval(bx-32,by-32,bx+32,by+32, fill="white", tags=tag)
        kruh.tag_bind(tag, "<Button-1>", lambda e, f=funkce: vyber(f))

    if ui["panel"]:
        kruh.create_image(0,MENU,anchor="nw",image=ui["panel"])
    else:
        kruh.create_rectangle(0,MENU,MENU,MENU + PANEL, fill="white")
    kruh.create_rectangle(0,0,0,0, fill="red",width=0, tags="zdravi")
    for i, nazev in enumerate(casy):
        sx = 50 + i * 100
        if not ui["panel"]:
            kruh.create_text(sx,MENU+55,text=nazev)
        kruh.create_text(sx, MENU + 82, tags=f"cas_{nazev}")
    prekresli()



        


#pohyb kocky 
NOHY = 124  
police = []
seznam_oken = []
kx, ky = x, y     
vx = vy = 0
smer = "left"
nalada = "idle"
drzim = False
dalsi_skok = 0

def pridej_polici():
    global kx, ky
    kx, ky = okno.winfo_x(), okno.winfo_y()
    p = tk.Toplevel(okno)
    p.overrideredirect(True)
    p.attributes("-topmost", True)
    p.attributes("-transparentcolor", Pruhlena)
    p.geometry(f"192x32+{kx - 32}+{ky + NOHY}")
    if ui["police"]:
        tk.Label(p, image=ui["police"], bg=Pruhlena, bd=0).pack()
    else:
        p.configure(bg="sienna")

    def chyt(e):
        p.chyceno = (e.x, e.y)

    def posun(e):
        p.geometry(f"+{e.x_root - p.chyceno[0]}+{e.y_root - p.chyceno[1]}")

    def smaz(e):
        police.remove(p)
        p.destroy()

    p.bind("<Button-1>", chyt)
    p.bind("<B1-Motion>", posun)
    p.bind("<Button-3>", smaz)
    police.append(p)

def plocha_pod(stred, nohy):
    zem = okna.podlaha()
    plochy = [zem]
    for p in police:
        if p.winfo_x() <= stred <= p.winfo_x() + 192:
            plochy.append(p.winfo_y())
    for i, (l, h, r, d) in enumerate(seznam_oken):
        zakryte = any(a <= stred <= c and b <= h <= e
                      for a, b, c, e in seznam_oken[:i])
        if l <= stred <= r and h > 40 and not zakryte:
            plochy.append(h)
    return min((v for v in plochy if v >= nohy - 12), default=zem)

def obnov_okna():
    global seznam_oken
    seznam_oken = okna.najdi_okna()
    okno.after(200, obnov_okna)

POVAHY = {
    "klidna": {"nalady": ["sleeping", "sleeping", "idle", "idle", "working", "walk"],  #The more of the actions the chance for the pet to do that action (sleeping,sleeping,idle) = 66%sleeping 33%idle
               "cas": (20, 45)},
    "stredni": {"nalady": ["idle", "working", "walk", "walk", "playing", "sleeping"],
                "cas": (10, 20)},
    "hrava": {"nalady": ["playing", "playing", "playing", "walk", "walk", "idle"],
              "cas": (5, 12)},
}
povaha = "stredni"
casovac_nalady = None

def nova_nalada():
    global nalada, smer, casovac_nalady
    if casovac_nalady:
        okno.after_cancel(casovac_nalady)
    if zdravi < 30:
        moznosti = ["sleeping", "sleeping", "idle"]
    else:
        moznosti = POVAHY[povaha]["nalady"]
    nalada = random.choice(moznosti)
    smer = random.choice(["left", "right"])
    od, do = POVAHY[povaha]["cas"]
    casovac_nalady = okno.after(random.randint(od, do) * 1000, nova_nalada)

def zmen_povahu():
    global povaha
    poradi = list(POVAHY)
    povaha = poradi[(poradi.index(povaha) + 1) % len(poradi)]
    nova_nalada()
    otevri_menu()

def chod(plocha):
    global kx, smer
    krok = -2 if smer == "left" else 2
    stred = kx + 64 + krok * 10
    kraj = not 40 < stred < okno.winfo_screenwidth() - 40
    if kraj or plocha_pod(stred, plocha) > plocha + 20:
        smer = "right" if smer == "left" else "left"
    else:
        kx += krok

def hraj_si(plocha):
    global vx, vy, smer, dalsi_skok
    dx = okno.winfo_pointerx() - (kx + 64)
    vyska = ky + 60 - okno.winfo_pointery()
    if abs(dx) < 50 and abs(vyska) < 60:
        return "playing"                      # myš je u ní, jde ji zvednout
    smer = "left" if dx < 0 else "right"
    if abs(dx) > 150:
        chod(plocha)
        return "walk"
    if time.time() > dalsi_skok:
        dalsi_skok = time.time() + 2
        vy = -math.sqrt(2.4 * max(40, min(vyska, 300)))
        vx = dx / (-vy / 1.2)
    return "playing"

def fyzika():
    global kx, ky, vx, vy
    okno.after(20, fyzika)
    if drzim:
        kx, ky = okno.winfo_x(), okno.winfo_y()
        vx = vy = 0
        return
    if menu:
        return

    vy = min(vy + 1.2, 25)
    kx += vx
    ky += vy
    kx = max(0, min(kx, okno.winfo_screenwidth() - Velikost))
    ky = min(ky, okna.podlaha() - NOHY)
    plocha = plocha_pod(kx + 64, ky + NOHY - vy)
    if vy >= 0 and ky + NOHY >= plocha:       # stojí
        ky = plocha - NOHY
        vx = vy = 0
        nova = nalada if rezim == "prace" else animace_rezimu[rezim]
        if nova == "walk":
            chod(plocha)
        elif nova == "playing":
            nova = hraj_si(plocha)
    else:                                     # je ve vzduchu
        nova = "jump"

    if nova in ("walk", "jump"):
        nova = f"{nova}_{smer}"
    if nova != stav:
        zmen_stav(nova)
    okno.geometry(f"+{int(kx)}+{int(ky)}")



#   myska
def stick (udalost):
    global posun_x, posun_y, tazeni ,drzim
    posun_x, posun_y = udalost.x, udalost.y
    tazeni = False
    drzim = True

def tahni(udalost):
    global tazeni, stav_predtim
    if not tazeni:
        if abs(udalost.x - posun_x) + abs(udalost.y - posun_y) < 5:
            return
        tazeni = True
        stav_predtim = stav
        zavri_menu()
        zmen_stav("holding")
    okno.geometry(f"+{udalost.x_root - posun_x}+{udalost.y_root - posun_y}")

def pust (udalost):
    global drzim, kx, ky 
    drzim = False
    if tazeni:
        kx,ky = okno.winfo_x(), okno.winfo_y()
    elif menu:
        zavri_menu()
    else:
        otevri_menu()


platno.bind("<Button-1>", stick)
platno.bind("<B1-Motion>", tahni)
platno.bind("<ButtonRelease-1>", pust)
zmen_stav(animace_rezimu[rezim])
tik()

obnov_okna()
nova_nalada()
fyzika()

okno.mainloop()


