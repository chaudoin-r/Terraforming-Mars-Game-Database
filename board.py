import tkinter as tk
from tkinter import ttk
import sqlite3
import math


DB_PATH = "terraforming_mars.db"


HEX_SIZE = 35


TILE_COLORS = {
    "Ocean": "#2b6cff",
    "Greenery": "#3cb043",
    "City": "#808080",
    "Capital": "#ffffff",
    "Special": "#8b5a2b"
}


SPECIAL_TILES = [
    "Mining Area",
    "Mining Area",
    "Ecological Zone",
    "Natural Preserve",
    "Mohole Area",
    "Restricted Area",
    "Commercial District",
    "Nuclear Zone",
    "Industrial Center",
    "Lava Flows"
]


PLAYER_COLORS = {
    "Red": "#e63946",
    "Blue": "#3a86ff",
    "Green": "#2a9d8f",
    "Yellow": "#ffbe0b",
    "Black": "#111111",
    "Purple": "#8338ec"
}


class TileEntryApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Tile Data Entry")

        self.hex_lookup = {}

        self.selected_game = None
        self.radius = 5

        self.build_ui()


    def build_ui(self):

        top = tk.Frame(self.root)
        top.pack(pady=10)

        tk.Label(top, text="Game").pack(side="left")

        self.game_var = tk.StringVar()

        self.game_menu = ttk.Combobox(top, textvariable=self.game_var, width=10)
        self.game_menu.pack(side="left", padx=10)

        self.game_menu.bind("<<ComboboxSelected>>", self.load_game)

        self.load_games()

        self.canvas = tk.Canvas(self.root, width=1000, height=800, bg="#222")
        self.canvas.pack()

        self.canvas.bind("<Button-1>", self.handle_click)


    def load_games(self):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("SELECT game_number FROM games ORDER BY game_number DESC")

        games = [str(r[0]) for r in c.fetchall()]

        conn.close()

        self.game_menu["values"] = games


    def load_game(self, event=None):

        self.selected_game = int(self.game_var.get())

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("SELECT map_id FROM games WHERE game_number=?", (self.selected_game,))
        map_id = c.fetchone()[0]

        conn.close()

        if map_id == 2:
            self.radius = 6
        else:
            self.radius = 5

        self.canvas.delete("all")
        self.hex_lookup.clear()

        self.draw_board()
        self.load_tiles()


    def hex_to_pixel(self, q, r):

        x = HEX_SIZE * math.sqrt(3) * (q + r/2) + 500
        y = HEX_SIZE * 1.5 * r + 350

        return x, y


    def polygon_points(self, x, y):

        pts = []

        for i in range(6):
            angle = math.radians(60 * i - 30)
            px = x + HEX_SIZE * math.cos(angle)
            py = y + HEX_SIZE * math.sin(angle)
            pts.extend([px, py])

        return pts


    def draw_board(self):

        r = self.radius

        for q in range(-r, r+1):

            r1 = max(-r, -q-r)
            r2 = min(r, -q+r)

            for rr in range(r1, r2+1):

                x, y = self.hex_to_pixel(q, rr)

                poly = self.canvas.create_polygon(
                    self.polygon_points(x, y),
                    outline="white",
                    fill="#333",
                    width=2
                )

                self.hex_lookup[poly] = (q, rr)


    def handle_click(self, event):

        item = self.canvas.find_closest(event.x, event.y)[0]

        if item not in self.hex_lookup:
            return

        q, r = self.hex_lookup[item]

        self.open_editor(item, q, r)


    def open_editor(self, item, q, r):

        win = tk.Toplevel(self.root)
        win.title(f"Tile {q},{r}")

        tk.Label(win, text=f"Tile {q},{r}").pack(pady=5)

        tk.Label(win, text="Tile Type").pack()

        tile_type = ttk.Combobox(win, values=list(TILE_COLORS.keys()))
        tile_type.pack()

        tk.Label(win, text="Special Tile").pack()

        special = ttk.Combobox(win, values=SPECIAL_TILES)
        special.pack()

        tk.Label(win, text="Owner").pack()

        owner = ttk.Combobox(win, values=list(PLAYER_COLORS.keys()))
        owner.pack()


        def save():

            t = tile_type.get()

            self.canvas.itemconfig(item, fill=TILE_COLORS.get(t, "#333"))

            if t != "Ocean" and owner.get():

                x, y = self.hex_center(item)

                self.canvas.create_oval(
                    x-6, y-6, x+6, y+6,
                    fill=PLAYER_COLORS.get(owner.get(), "white"),
                    outline=""
                )

            self.save_tile(q, r, t, special.get(), owner.get())

            win.destroy()


        tk.Button(win, text="Save", command=save).pack(pady=10)


    def hex_center(self, item):

        coords = self.canvas.coords(item)

        xs = coords[0::2]
        ys = coords[1::2]

        return sum(xs)/6, sum(ys)/6


    def save_tile(self, q, r, tile_type, special, owner):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("""
        INSERT OR REPLACE INTO tiles
        (game_number,q,r,tile_type,special_type,owner)
        VALUES (?,?,?,?,?,?)
        """, (
            self.selected_game,
            q,
            r,
            tile_type,
            special,
            owner
        ))

        conn.commit()
        conn.close()


    def load_tiles(self):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("""
        SELECT q,r,tile_type,owner
        FROM tiles
        WHERE game_number=?
        """, (self.selected_game,))

        rows = c.fetchall()

        conn.close()

        for item,(q,r) in self.hex_lookup.items():

            for rq,rr,tile,owner in rows:

                if q == rq and r == rr:

                    self.canvas.itemconfig(item, fill=TILE_COLORS.get(tile,"#333"))

                    if owner:

                        x,y = self.hex_center(item)

                        self.canvas.create_oval(
                            x-6,y-6,x+6,y+6,
                            fill=PLAYER_COLORS.get(owner,"white"),
                            outline=""
                        )


if __name__ == "__main__":

    root = tk.Tk()

    app = TileEntryApp(root)

    root.mainloop()