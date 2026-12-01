import tkinter as tk
from tkinter import ttk
import sqlite3
import math

DB_PATH = r"C:\Users\rmcot\Documents\Terraforming Mars\terraforming_mars.db"

HEX_SIZE = 36

TILE_COLORS = {
    "Ocean": "#2b6cff",
    "Greenery": "#3cb043",
    "City": "#808080",
    "Capital": "#ffffff",
    "Special": "#8b5a2b"
}

SPECIAL_TILES = [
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


class TileEntryApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Terraforming Mars Tile Entry")

        self.hex_lookup = {}
        self.player_colors = {}
        self.owner_dots = {}

        self.current_tile = None
        self.current_player = None
        self.current_special = None

        self.game_number = None
        self.final_generation = None
        self.radius = 4

        self.build_ui()

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def build_ui(self):

        top = tk.Frame(self.root)
        top.pack(fill="x", pady=5)

        tk.Label(top, text="Game").pack(side="left")

        self.game_var = tk.StringVar()

        self.game_menu = ttk.Combobox(top, textvariable=self.game_var, width=10)
        self.game_menu.pack(side="left", padx=10)
        self.game_menu.bind("<<ComboboxSelected>>", self.load_game)

        tk.Label(top, text="Generation").pack(side="left", padx=10)

        self.gen_var = tk.StringVar()

        self.gen_menu = ttk.Combobox(top, textvariable=self.gen_var, width=8)
        self.gen_menu.pack(side="left")
        self.gen_menu.bind("<<ComboboxSelected>>", self.change_generation)

        self.load_games()

        main = tk.Frame(self.root)
        main.pack(fill="both", expand=True)

        self.left_panel = tk.Frame(main, width=200)
        self.left_panel.pack(side="left", fill="y")

        board_frame = tk.Frame(main)
        board_frame.pack(side="right", fill="both", expand=True)

        self.canvas = tk.Canvas(board_frame, bg="#1e1e1e")
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self.handle_click)
        self.canvas.bind("<Button-3>", self.erase_tile)
        self.canvas.bind("<MouseWheel>", self.zoom)

        self.build_palette()

        self.status = tk.Label(self.root, text="Tile=None | Player=None", anchor="w")
        self.status.pack(fill="x")

    # --------------------------------------------------
    # Load games
    # --------------------------------------------------

    def load_games(self):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("SELECT game_number FROM games ORDER BY game_number DESC")
        games = [str(r[0]) for r in c.fetchall()]

        conn.close()

        self.game_menu["values"] = games

    # --------------------------------------------------
    # Load selected game
    # --------------------------------------------------

    def load_game(self, event=None):

        if not self.game_var.get():
            return

        self.game_number = int(self.game_var.get())

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute(
            "SELECT map_id, final_generation FROM games WHERE game_number=?",
            (self.game_number,)
        )

        row = c.fetchone()

        if not row:
            conn.close()
            return

        map_id, final_generation = row

        # -------------------------------
        # Map size
        # -------------------------------

        map_id = int(map_id)

        if map_id == 2:
            self.radius = 5
        else:
            self.radius = 4

        # -------------------------------
        # Final generation
        # -------------------------------

        if final_generation is None:
            self.final_generation = 0
        else:
            self.final_generation = int(final_generation)

        # -------------------------------
        # Generation dropdown
        # -------------------------------

        gens = ["Final"] + [str(i) for i in range(1, self.final_generation + 1)]

        self.gen_menu["values"] = gens
        self.gen_var.set("Final")

        conn.close()

        # -------------------------------
        # Load players + board
        # -------------------------------

        self.load_players()

        self.canvas.delete("all")
        self.hex_lookup.clear()
        self.owner_dots.clear()

        self.draw_board()
        self.load_tiles()

    # --------------------------------------------------
    # Generation switch
    # --------------------------------------------------

    def change_generation(self, event=None):

        self._autofill_generation()

        self.canvas.delete("all")
        self.hex_lookup.clear()
        self.owner_dots.clear()

        self.draw_board()
        self.load_tiles()

    def _autofill_generation(self):

        if self.game_number is None:
            return

        gen = self.gen_var.get()

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        if gen == "Final":
            c.execute(
                "SELECT COUNT(*) FROM tiles WHERE game_number=?",
                (self.game_number,)
            )
            if c.fetchone()[0] == 0 and self.final_generation > 0:
                c.execute("""
                    INSERT OR REPLACE INTO tiles
                        (game_number, q, r, tile_type, special_type, owner)
                    SELECT game_number, q, r, tile_type, special_type, owner
                    FROM tiles_generations
                    WHERE game_number=? AND generation=?
                """, (self.game_number, self.final_generation))
                conn.commit()
        else:
            current_gen = int(gen)
            if current_gen > 1:
                c.execute(
                    "SELECT COUNT(*) FROM tiles_generations WHERE game_number=? AND generation=?",
                    (self.game_number, current_gen)
                )
                if c.fetchone()[0] == 0:
                    c.execute("""
                        INSERT OR REPLACE INTO tiles_generations
                            (game_number, generation, q, r, tile_type, special_type, owner)
                        SELECT game_number, ?, q, r, tile_type, special_type, owner
                        FROM tiles_generations
                        WHERE game_number=? AND generation=?
                    """, (current_gen, self.game_number, current_gen - 1))
                    conn.commit()

        conn.close()

    # --------------------------------------------------
    # Player loading
    # --------------------------------------------------

    def load_players(self):

        for w in self.left_panel.winfo_children():
            w.destroy()

        self.build_palette()

        conn = sqlite3.connect(DB_PATH)
        a = conn.cursor()
        c = conn.cursor()

        a.execute(
            "SELECT game_id FROM games WHERE game_number=?",
            (self.game_number,)
        )

        game_id = a.fetchone()[0]

        c.execute(
            "SELECT name,color FROM players_games WHERE game_id=?",
            (game_id,)
        )

        rows = c.fetchall()

        conn.close()

        tk.Label(self.left_panel, text="Players").pack(pady=10)

        self.player_colors = {}

        for name, color in rows:

            self.player_colors[name] = color

            row = tk.Frame(self.left_panel)
            row.pack(pady=2)

            dot = tk.Canvas(row, width=16, height=16)
            dot.create_oval(2,2,14,14,fill=color)
            dot.pack(side="left")

            tk.Button(
                row,
                text=name,
                command=lambda n=name: self.set_player(n)
            ).pack(side="left")

    # --------------------------------------------------
    # Tile palette
    # --------------------------------------------------

    def build_palette(self):

        tk.Label(self.left_panel, text="Tiles").pack(pady=5)

        for t in TILE_COLORS:

            b = tk.Button(
                self.left_panel,
                text=t,
                bg=TILE_COLORS[t],
                width=18,
                command=lambda t=t: self.set_tile(t)
            )

            b.pack(pady=2)

        tk.Button(
            self.left_panel,
            text="Reserve",
            bg="#555555",
            fg="white",
            width=18,
            command=lambda: self.set_tile("Reserved")
        ).pack(pady=2)

        tk.Button(
            self.left_panel,
            text="Nomad",
            bg="#997700",
            fg="white",
            width=18,
            command=lambda: self.set_tile("Nomad")
        ).pack(pady=2)

        tk.Label(self.left_panel, text="Special Tile").pack(pady=8)

        self.special_var = tk.StringVar()

        self.special_menu = ttk.Combobox(
            self.left_panel,
            textvariable=self.special_var,
            values=SPECIAL_TILES,
            width=18
        )

        self.special_menu.pack()
        self.special_menu.bind(
            "<<ComboboxSelected>>",
            lambda e: self.set_special(self.special_var.get())
        )

    def set_tile(self, t):
        self.current_tile = t
        self.update_status()

    def set_player(self, name):
        self.current_player = name
        self.update_status()

    def set_special(self, value):
        self.current_special = value

    # --------------------------------------------------
    # Status
    # --------------------------------------------------

    def update_status(self):

        self.status.config(
            text=f"Tile={self.current_tile} | Player={self.current_player}"
        )

    # --------------------------------------------------
    # Hex geometry
    # --------------------------------------------------

    def hex_to_pixel(self, q, r):

        x = HEX_SIZE * math.sqrt(3) * (q + r/2) + 500
        y = HEX_SIZE * 1.5 * r + 350

        return x, y

    def hex_points(self, x, y):

        pts = []

        for i in range(6):

            angle = math.radians(60*i - 30)

            px = x + HEX_SIZE * math.cos(angle)
            py = y + HEX_SIZE * math.sin(angle)

            pts.extend([px,py])

        return pts

    # --------------------------------------------------
    # Draw board
    # --------------------------------------------------

    def draw_board(self):

        r = self.radius

        for q in range(-r, r+1):

            r1 = max(-r, -q-r)
            r2 = min(r, -q+r)

            for rr in range(r1, r2+1):

                x,y = self.hex_to_pixel(q,rr)

                poly = self.canvas.create_polygon(
                    self.hex_points(x,y),
                    outline="white",
                    fill="#333",
                    width=2
                )

                self.hex_lookup[poly] = (q,rr)

    # --------------------------------------------------
    # Placement
    # --------------------------------------------------

    def handle_click(self,event):

        item = self.canvas.find_closest(event.x,event.y)[0]

        if item not in self.hex_lookup:
            return

        if self.current_tile is None:
            return

        q,r = self.hex_lookup[item]

        is_reserved = (self.current_tile == "Reserved")
        is_nomad = (self.current_tile == "Nomad")
        if not is_reserved and not is_nomad and self.current_tile not in TILE_COLORS:
            return

        if not is_reserved and not is_nomad:
            self.canvas.itemconfig(item, fill=TILE_COLORS[self.current_tile])

        if item in self.owner_dots:
            self.canvas.delete(self.owner_dots[item])
            del self.owner_dots[item]

        if is_nomad:
            x, y = self.hex_center(item)
            self.owner_dots[item] = self.canvas.create_rectangle(
                x-6, y-6, x+6, y+6, fill="#FFD700", outline=""
            )
            self.save_tile(q, r, self.current_tile, None, None)
            return

        is_ocean = (self.current_tile == "Ocean")
        is_special = (self.current_tile == "Special")

        if not is_ocean and self.current_player:
            x,y = self.hex_center(item)
            dot = self.canvas.create_oval(
                x-6,y-6,x+6,y+6,
                fill=self.player_colors[self.current_player],
                outline=""
            )
            self.owner_dots[item] = dot

        owner = None if is_ocean else self.current_player
        special = self.current_special if is_special else None
        self.save_tile(q, r, self.current_tile, owner, special)

    # --------------------------------------------------
    # Hex center
    # --------------------------------------------------

    def hex_center(self,item):

        coords = self.canvas.coords(item)

        xs = coords[0::2]
        ys = coords[1::2]

        return sum(xs)/6, sum(ys)/6

    # --------------------------------------------------
    # Zoom
    # --------------------------------------------------

    def zoom(self,event):

        factor = 1.1 if event.delta > 0 else 0.9
        self.canvas.scale("all",event.x,event.y,factor,factor)

    # --------------------------------------------------
    # Erase
    # --------------------------------------------------

    def erase_tile(self,event):

        item = self.canvas.find_closest(event.x,event.y)[0]

        if item not in self.hex_lookup:
            return

        q,r = self.hex_lookup[item]

        self.canvas.itemconfig(item,fill="#333")

        if item in self.owner_dots:
            self.canvas.delete(self.owner_dots[item])
            del self.owner_dots[item]

        self.delete_tile(q,r)

    # --------------------------------------------------
    # Database
    # --------------------------------------------------

    def save_tile(self,q,r,tile_type,owner,special):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        gen = self.gen_var.get()

        if gen == "Final":

            c.execute("""
            INSERT OR REPLACE INTO tiles
            (game_number,q,r,tile_type,special_type,owner)
            VALUES (?,?,?,?,?,?)
            """,(self.game_number,q,r,tile_type,special,owner))

        else:

            generation = int(gen)

            c.execute("""
            INSERT OR REPLACE INTO tiles_generations
            (game_number,generation,q,r,tile_type,special_type,owner)
            VALUES (?,?,?,?,?,?,?)
            """,(self.game_number,generation,q,r,tile_type,special,owner))

        conn.commit()
        conn.close()


    def delete_tile(self,q,r):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        gen = self.gen_var.get()

        if gen == "Final":

            c.execute("""
            DELETE FROM tiles
            WHERE game_number=? AND q=? AND r=?
            """,(self.game_number,q,r))

        else:

            generation = int(gen)

            c.execute("""
            DELETE FROM tiles_generations
            WHERE game_number=? AND generation=? AND q=? AND r=?
            """,(self.game_number,generation,q,r))

        conn.commit()
        conn.close()


    def load_tiles(self):

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        gen = self.gen_var.get()

        if gen == "Final":

            c.execute("""
            SELECT q,r,tile_type,owner
            FROM tiles
            WHERE game_number=?
            """,(self.game_number,))

        else:

            generation = int(gen)

            c.execute("""
            SELECT q,r,tile_type,owner
            FROM tiles_generations
            WHERE game_number=? AND generation=?
            """,(self.game_number,generation))

        rows = c.fetchall()

        conn.close()

        for item,(q,r) in self.hex_lookup.items():

            for rq,rr,tile,owner in rows:

                if q==rq and r==rr:

                    if tile not in ("Reserved", "Nomad"):
                        self.canvas.itemconfig(item, fill=TILE_COLORS.get(tile, "#333"))

                    if tile == "Nomad":
                        x, y = self.hex_center(item)
                        self.owner_dots[item] = self.canvas.create_rectangle(
                            x-6, y-6, x+6, y+6, fill="#FFD700", outline=""
                        )
                    elif owner:

                        x,y = self.hex_center(item)

                        dot = self.canvas.create_oval(
                            x-6,y-6,x+6,y+6,
                            fill=self.player_colors.get(owner,"white"),
                            outline=""
                        )

                        self.owner_dots[item] = dot


if __name__ == "__main__":

    root = tk.Tk()

    app = TileEntryApp(root)

    root.mainloop()