import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from collections import defaultdict
import math

DB_NAME = r"C:\Users\rmcot\Documents\Terraforming Mars\terraforming_mars.db"

HEX_SIZE = 36

PLAYER_COLOR_MAP = {
    "Red": "#ff0000",
    "Blue": "#0000ff",
    "Green": "#00a000",
    "Yellow": "#ffff00",
    "Black": "#000000",
    "White": "#ffffff"
}

TILE_COLORS = {
    "Ocean": "#2b6cff",
    "Greenery": "#3cb043",
    "City": "#808080",
    "Capital": "#ffffff",
    "Special": "#8b5a2b"
}

PARTIES = ["Mars First", "Scientists", "Unity", "Greens", "Reds", "Kelvinists"]

PLAYER_LABEL_COLORS = {
    "Red":    "#cc0000",
    "Blue":   "#0000cc",
    "Green":  "#007700",
    "Yellow": "#886600",
    "Black":  "#000000",
    "White":  "#777777",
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
    "Lava Flows",
    "Magnetic Field Generator",
    "Great Dam",
    "Deimos Down"
]

game_number = 1

# --------------------------------------------------
# Autocomplete Combobox
# --------------------------------------------------
class AutocompleteCombobox(ttk.Combobox):

    def set_completion_list(self, completion_list):
        self._completion_list = sorted([x for x in completion_list if x is not None], key=str.lower)
        self["values"] = self._completion_list
        self.bind("<KeyRelease>", self._on_keyrelease)

    def _on_keyrelease(self, event):
        value = self.get().lower()

        if value == "":
            data = self._completion_list
        else:
            data = [
                item for item in self._completion_list
                if value in item.lower()
            ]

        self["values"] = data

        if data:
            self.event_generate("<Down>")


# --------------------------------------------------
# Main App
# --------------------------------------------------
class DataEntryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Entry Tool")
        self.root.geometry("1000x600")

        self.cards_by_type = {}
        self.card_counts = {}
        self.players = []
        self.generations = []
        self.current_gen_index = 0
        self.entries = []

        self.start_time = ""
        self.total_generations = 1
        self.current_game_id = None
        self.selected_expansions = []
        self.selected_colonies = []
        self.available_milestones = []
        self.available_awards = []

        self.build_ui()
    
    def create_game(self, game_data):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT map_id FROM maps WHERE name = ?", (game_data["map"],))
        result = cursor.fetchone()

        if result is None:
            raise ValueError(f"Map not found: {game_data['map']}")

        map_id = result[0]

        cursor.execute("""
            INSERT INTO games (
                game_number, date, map_id, game_type, expansions,
                num_players, duration_minutes, final_generation, winner,
                selected_colonies_list, start_time,
                available_milestones, available_awards
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            game_data["game_number"],
            game_data["date"],
            map_id,
            game_data["game_type"],
            game_data["expansions"],
            game_data["num_players"],
            game_data["duration_minutes"],
            game_data["final_generation"],
            game_data["winner_player_id"],
            game_data.get("selected_colonies_list", ""),
            game_data.get("start_time", ""),
            game_data.get("available_milestones", ""),
            game_data.get("available_awards", "")
        ))

        game_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return game_id
    
    def get_all_player_names(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM players ORDER BY name")
        names = [row[0] for row in cursor.fetchall()]
        conn.close()
        return names

    def get_all_corporations(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM corporations ORDER BY name")
        names = [row[0] for row in cursor.fetchall()]
        conn.close()
        return names

    def get_all_preludes(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM preludes WHERE name IS NOT NULL ORDER BY name")
        names = [row[0] for row in cursor.fetchall()]
        conn.close()
        return names

    # --------------------------------------------------
    # Hex geometry
    # --------------------------------------------------

    def hex_to_pixel(self, q, r, radius):
        x = HEX_SIZE * math.sqrt(3) * (q + r/2) + 500
        y = HEX_SIZE * 1.5 * r + 350
        return x, y

    def hex_points(self, x, y):
        pts = []
        for i in range(6):
            angle = math.radians(60*i - 30)
            px = x + HEX_SIZE * math.cos(angle)
            py = y + HEX_SIZE * math.sin(angle)
            pts.extend([px, py])
        return pts

    def get_all_colonies(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM colonies ORDER BY name")
        names = [row[0] for row in cursor.fetchall()]
        conn.close()
        return names

    def get_all_maps(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM maps ORDER BY map_id")
        names = [row[0] for row in cursor.fetchall()]
        conn.close()
        return names
    
    def get_map_id(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT map_id FROM games WHERE game_id = ?", (self.current_game_id,))
        map_id = cursor.fetchone()[0]

        conn.close()
        return map_id
    
    def get_all_milestones(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM milestones ORDER BY name")
        data = [r[0] for r in cursor.fetchall()]
        conn.close()
        return data

    def get_all_awards(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM awards ORDER BY name")
        data = [r[0] for r in cursor.fetchall()]
        conn.close()
        return data

    def get_distant_events(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT distant_event FROM global_events WHERE distant_event IS NOT NULL ORDER BY distant_event")
        data = [r[0] for r in cursor.fetchall()]
        conn.close()
        return data

    def get_current_events(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT current_event FROM global_events WHERE current_event IS NOT NULL ORDER BY current_event")
        data = [r[0] for r in cursor.fetchall()]
        conn.close()
        return data

    def get_current_event_for_distant(self, distant_name):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT current_event FROM global_events WHERE distant_event = ?", (distant_name,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else ""

    def get_player_colors_in_game(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name, color FROM players_games WHERE game_id = ? ORDER BY start_position", (self.current_game_id,))
        result = {name: color for name, color in cursor.fetchall()}
        conn.close()
        return result

    def get_map_milestones(self):
        if "Milestones & Awards" in self.selected_expansions and self.available_milestones:
            return self.available_milestones
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM milestones WHERE map_id = ?", (self.get_map_id(),))
        data = [r[0] for r in cursor.fetchall()]
        conn.close()
        return data

    def get_map_awards(self):
        if "Milestones & Awards" in self.selected_expansions and self.available_awards:
            return self.available_awards
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM awards WHERE map_id = ?", (self.get_map_id(),))
        data = [r[0] for r in cursor.fetchall()]
        conn.close()
        return data
    
    def clear_content(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

    def new_game(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT MAX(game_number) FROM games")
        result = cursor.fetchone()[0]

        conn.close()

        if result is None:
            self.game_number = 1
        else:
            self.game_number = result + 1

        self.render_new_game_form()

    def build_ui(self):
        top = tk.Frame(self.root)
        top.pack(fill="x", pady=10)

        tk.Button(top, text="New Game", command=self.new_game).pack(side="left", padx=5)
        tk.Button(top, text="Edit Game", command=self.edit_game).pack(side="left", padx=5)

        self.gen_label = tk.Label(top, text="")
        self.gen_label.pack(side="right", padx=10)

        # Scrollable canvas
        self.canvas = tk.Canvas(self.root)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)

        self.scroll_frame = tk.Frame(self.canvas)

        self.scroll_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.scroll_frame_window = self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")

        # Bind canvas resize to update the scroll_frame window size
        self.canvas.bind("<Configure>", self.on_canvas_configure)

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def on_canvas_configure(self, event):
        # Resize the scroll_frame window to fill the canvas
        self.canvas.itemconfig(self.scroll_frame_window, width=event.width, height=event.height)

    def render_new_game_form(self):
        self.clear_content()

        frame = tk.Frame(self.scroll_frame)
        frame.pack(pady=10, padx=10, anchor="w")

        # Game Number (display only)
        tk.Label(frame, text=f"Game #: {self.game_number}", font=("Arial", 14)).pack(anchor="w", pady=5)

        # Create container for columns
        columns_frame = tk.Frame(frame)
        columns_frame.pack(fill="x")

        # Create two columns
        left_frame = tk.Frame(columns_frame)
        left_frame.pack(side="left", padx=(0, 20))

        right_frame = tk.Frame(columns_frame)
        right_frame.pack(side="left")

        # ------------------------- Left Column -------------------------
        # Date
        tk.Label(left_frame, text="Date:").pack(anchor="w")
        date_entry = tk.Entry(left_frame)
        date_entry.pack(anchor="w", pady=5)

        # Start Time
        tk.Label(left_frame, text="Start Time (HH:MM):").pack(anchor="w")
        start_time_entry = tk.Entry(left_frame)
        start_time_entry.pack(anchor="w", pady=5)

        # Number of Players
        tk.Label(left_frame, text="Number of Players:").pack(anchor="w")
        num_players_box = ttk.Combobox(left_frame, values=[1,2,3,4,5], state="readonly")
        num_players_box.pack(anchor="w", pady=5)

        # Number of Generations
        tk.Label(left_frame, text="Number of Generations:").pack(anchor="w")
        gen_count_box = tk.Spinbox(left_frame, from_=1, to=20, width=5)
        gen_count_box.pack(anchor="w", pady=5)

        # ------------------------- Right Column -------------------------
        # Game Type
        tk.Label(right_frame, text="Game Type:").pack(anchor="w")
        game_type_box = ttk.Combobox(right_frame, values=["Standard", "Drafting", "Speed"], state="readonly")
        game_type_box.pack(anchor="w", pady=5)

        # Map dropdown
        tk.Label(right_frame, text="Map:").pack(anchor="w")
        map_box = ttk.Combobox(right_frame, values=self.get_all_maps(), state="readonly")
        map_box.pack(anchor="w", pady=5)

        # Expansions (checkboxes)
        tk.Label(right_frame, text="Expansions:").pack(anchor="w")

        expansion_names = ["Prelude", "Prelude 2", "Venus Next", "Colonies", "Turmoil", "Milestones & Awards"]
        expansion_vars = {}

        for name in expansion_names:
            var = tk.BooleanVar()
            expansion_vars[name] = var
            tk.Checkbutton(right_frame, text=name, variable=var).pack(anchor="w")

        # -------------------------
        # Colonies selector button
        # -------------------------
        colony_options = self.get_all_colonies()

        active_colonies_vars = {}
        selected_colonies = []

        colonies_button = tk.Button(right_frame, text="Select Active Colonies")
        # leave it not packed; update_colonies_visibility will pack if needed
        # colonies_button.pack_forget()

        def open_colony_selector():
            selector = tk.Toplevel(self.root)
            selector.title("Active Colonies")

            for colony in colony_options:
                var = active_colonies_vars.setdefault(colony, tk.BooleanVar())
                tk.Checkbutton(selector, text=colony, variable=var).pack(anchor="w")

            def save_colonies():
                selected_colonies.clear()

                for colony, var in active_colonies_vars.items():
                    if var.get():
                        selected_colonies.append(colony)

                if selected_colonies:
                    colonies_button.config(text="Colonies: " + ", ".join(selected_colonies))
                else:
                    colonies_button.config(text="Select Active Colonies")

                selector.destroy()

            tk.Button(selector, text="Done", command=save_colonies).pack(pady=5)

        colonies_button.config(command=open_colony_selector)

        def update_colonies_visibility(*args):
            if expansion_vars["Colonies"].get():
                colonies_button.pack(anchor="w", pady=5)
            else:
                colonies_button.pack_forget()
                selected_colonies.clear()
                colonies_button.config(text="Select Active Colonies")

        expansion_vars["Colonies"].trace_add("write", update_colonies_visibility)

        # set initial state AFTER trace is bound
        update_colonies_visibility()

        # -------------------------
        # Milestones & Awards selector button
        # -------------------------
        all_milestone_options = self.get_all_milestones()
        all_award_options = self.get_all_awards()

        active_milestone_vars = {}
        active_award_vars = {}
        selected_milestones = []
        selected_awards = []

        ma_button = tk.Button(right_frame, text="Select Milestones & Awards")

        def open_ma_selector():
            selector = tk.Toplevel(self.root)
            selector.title("Select Milestones & Awards")
            selector.geometry("480x500")

            # --- scrollable area ---
            canvas = tk.Canvas(selector)
            scrollbar = ttk.Scrollbar(selector, orient="vertical", command=canvas.yview)
            content = tk.Frame(canvas)

            content.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            canvas.create_window((0, 0), window=content, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            left_f = tk.Frame(content)
            left_f.pack(side="left", padx=10, pady=10, anchor="n")
            right_f = tk.Frame(content)
            right_f.pack(side="left", padx=10, pady=10, anchor="n")

            ms_count_var = tk.StringVar(value=f"Milestones: {len(selected_milestones)}/5")
            aw_count_var = tk.StringVar(value=f"Awards: {len(selected_awards)}/5")

            tk.Label(left_f, textvariable=ms_count_var, font=("Arial", 10, "bold")).pack(anchor="w")
            tk.Label(right_f, textvariable=aw_count_var, font=("Arial", 10, "bold")).pack(anchor="w")

            def update_counts(*_):
                ms_count_var.set(f"Milestones: {sum(1 for v in active_milestone_vars.values() if v.get())}/5")
                aw_count_var.set(f"Awards: {sum(1 for v in active_award_vars.values() if v.get())}/5")

            for ms in all_milestone_options:
                var = active_milestone_vars.setdefault(ms, tk.BooleanVar(value=ms in selected_milestones))
                var.trace_add("write", update_counts)
                tk.Checkbutton(left_f, text=ms, variable=var).pack(anchor="w")

            for aw in all_award_options:
                var = active_award_vars.setdefault(aw, tk.BooleanVar(value=aw in selected_awards))
                var.trace_add("write", update_counts)
                tk.Checkbutton(right_f, text=aw, variable=var).pack(anchor="w")

            def save_ma():
                selected_milestones.clear()
                selected_awards.clear()
                for ms, var in active_milestone_vars.items():
                    if var.get():
                        selected_milestones.append(ms)
                for aw, var in active_award_vars.items():
                    if var.get():
                        selected_awards.append(aw)
                ms_label = f"{len(selected_milestones)} milestones, {len(selected_awards)} awards"
                ma_button.config(text=f"M&A: {ms_label}")
                selector.destroy()

            tk.Button(selector, text="Done", command=save_ma).pack(side="bottom", pady=8)

        ma_button.config(command=open_ma_selector)

        def update_ma_visibility(*args):
            if expansion_vars["Milestones & Awards"].get():
                ma_button.pack(anchor="w", pady=5)
            else:
                ma_button.pack_forget()
                selected_milestones.clear()
                selected_awards.clear()
                ma_button.config(text="Select Milestones & Awards")

        expansion_vars["Milestones & Awards"].trace_add("write", update_ma_visibility)
        update_ma_visibility()

        # ------------------------- Save Button (below both columns) -------------------------
        save_frame = tk.Frame(frame)
        save_frame.pack(fill="x", pady=20)

        def save_game():
            expansions_selected = [
                name for name, var in expansion_vars.items() if var.get()
            ]

            # optional: allow blank date/time
            self.start_time = start_time_entry.get().strip()
            self.total_generations = int(gen_count_box.get()) if gen_count_box.get().strip() else 1

            game_data = {
                "game_number": self.game_number,
                "date": date_entry.get().strip() or None,
                "map": map_box.get().strip() or None,
                "game_type": game_type_box.get().strip() or None,
                "expansions": ", ".join(expansions_selected),
                "num_players": int(num_players_box.get()) if num_players_box.get().strip() else 1,
                "duration_minutes": None,
                "final_generation": self.total_generations,
                "winner_player_id": None,
                "selected_colonies_list": ",".join(selected_colonies),
                "start_time": start_time_entry.get().strip(),
                "available_milestones": ",".join(selected_milestones),
                "available_awards": ",".join(selected_awards)
            }

            game_id = self.create_game(game_data)
            self.selected_colonies = selected_colonies
            self.available_milestones = selected_milestones[:]
            self.available_awards = selected_awards[:]
            self.current_game_id = game_id
            self.selected_expansions = expansions_selected
            self.num_players = num_players_box.get() or "1"

            self.render_player_entry()

        tk.Button(save_frame, text="Save Game", command=save_game).pack()


    def edit_game(self):
        popup = tk.Toplevel(self.root)
        popup.title("Select Game to Edit")
        popup.geometry("600x400")

        tk.Label(popup, text="Select a game to edit:", font=("Arial", 12)).pack(pady=10)

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT g.game_id, g.game_number, g.date, m.name, g.num_players, g.final_generation
            FROM games g
            LEFT JOIN maps m ON g.map_id = m.map_id
            ORDER BY g.game_number DESC
        """)
        games = cursor.fetchall()
        conn.close()

        if not games:
            messagebox.showinfo("No Games", "No games found in database.")
            popup.destroy()
            return

        listbox = tk.Listbox(popup, width=70, height=15)
        listbox.pack(padx=10, pady=5, fill="both", expand=True)

        game_ids = []
        for game_id, game_number, date, map_name, num_players, final_gen in games:
            display = (
                f"Game #{game_number}  |  {date or 'No date'}  |  "
                f"{map_name or 'Unknown map'}  |  {num_players}P  |  {final_gen} gens"
            )
            listbox.insert(tk.END, display)
            game_ids.append((game_id, game_number, num_players, final_gen))

        def load_selected():
            selection = listbox.curselection()
            if not selection:
                return

            game_id, game_number, num_players, final_gen = game_ids[selection[0]]

            conn2 = sqlite3.connect(DB_NAME)
            cur2 = conn2.cursor()

            cur2.execute(
                "SELECT expansions, selected_colonies_list, available_milestones, available_awards FROM games WHERE game_id = ?",
                (game_id,)
            )
            row = cur2.fetchone()
            conn2.close()

            expansions = []
            selected_colonies = []
            available_milestones = []
            available_awards = []
            if row:
                if row[0]:
                    expansions = [e.strip() for e in row[0].split(",") if e.strip()]
                if row[1]:
                    selected_colonies = [c.strip() for c in row[1].split(",") if c.strip()]
                if row[2]:
                    available_milestones = [m.strip() for m in row[2].split(",") if m.strip()]
                if row[3]:
                    available_awards = [a.strip() for a in row[3].split(",") if a.strip()]

            self.current_game_id = game_id
            self.game_number = game_number
            self.selected_expansions = expansions
            self.selected_colonies = selected_colonies
            self.available_milestones = available_milestones
            self.available_awards = available_awards
            self.total_generations = final_gen
            self.start_time = ""
            self.num_players = str(num_players)
            self.current_gen_index = 0

            popup.destroy()
            self.render_generation_entry()
            self.load_generation()

        tk.Button(popup, text="Edit Selected Game", command=load_selected).pack(pady=10)

    def next_or_endgame(self):
        self.save_current_generation()
        if self.current_gen_index + 1 >= self.total_generations:
            self.render_endgame_entry()
        else:
            prev_gen = self.current_gen_index + 1
            self.current_gen_index += 1
            new_gen = self.current_gen_index + 1
            
            # Copy tiles from previous generation to new generation
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO tiles_generations (game_number, generation, q, r, tile_type, special_type, owner)
                SELECT game_number, ?, q, r, tile_type, special_type, owner
                FROM tiles_generations
                WHERE game_number = ? AND generation = ?
            """, (new_gen, self.game_number, prev_gen))
            
            conn.commit()
            conn.close()
            
            self.render_generation_entry()
            self.load_generation()

    def next_generation(self):
        self.next_or_endgame()

    def prev_generation(self):
        if self.current_gen_index > 0:
            self.save_current_generation()
            self.current_gen_index -= 1
            self.render_generation_entry()
            self.load_generation()

    def load_generation(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        gen = self.current_gen_index + 1

        # --- Globals ---
        cursor.execute("""
            SELECT temp, oxygen, oceans, venus,
                temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed,
                end_time
            FROM generations
            WHERE game_id = ? AND gen_number = ?
        """, (self.current_game_id, gen))

        row = cursor.fetchone()

        if row:
            t, o, oc, v, tm, om, ocm, vm, end_time = row

            if self.temp_var: self.temp_var.set(t)
            if self.oxygen_var: self.oxygen_var.set(o)
            if self.oceans_var: self.oceans_var.set(oc)
            if self.venus_var: self.venus_var.set(v)

            if end_time and hasattr(self, "end_time_var"):
                self.end_time_var.set(end_time)

        # --- Player TR ---
        cursor.execute("""
            SELECT name, tr, trade_fleets, colonies, colonies_visited
            FROM players_generations
            WHERE game_id = ? AND gen_num = ?
        """, (self.current_game_id, gen))

        for name, tr, fleets, colonies, cols_visited in cursor.fetchall():
            if name in self.tr_vars:
                self.tr_vars[name].set(tr)
            if name in self.fleet_vars:
                self.fleet_vars[name].set(fleets)

            # load colony counts
            if hasattr(self, "colony_count_vars") and colonies:
                for part in colonies.split(","):
                    cname, cval = part.split(":")
                    if cname in self.colony_count_vars:
                        self.colony_count_vars[cname][name].set(int(cval))

            # load colony visits
            if hasattr(self, "colony_visit_vars") and cols_visited:
                for colony in cols_visited.split(","):
                    colony = colony.strip()
                    if colony in self.colony_visit_vars:
                        self.colony_visit_vars[colony].set(name)

        # --- Turmoil ---
        if "Turmoil" in self.selected_expansions and hasattr(self, "turmoil_distant_var"):
            cursor.execute("""
                SELECT ruling_party, chairman, dominant_party,
                       distant_event, coming_event, current_event,
                       party_leaders, neutral_delegates
                FROM generations WHERE game_id = ? AND gen_number = ?
            """, (self.current_game_id, gen))
            trow = cursor.fetchone()
            if trow and any(v for v in trow):
                ruling, chair, dominant, distant, coming, current, leaders_str, neutral_str = trow
                if ruling:   self.turmoil_ruling_var.set(ruling)
                if chair:    self.turmoil_chairman_var.set(chair)
                if dominant: self.turmoil_dominant_var.set(dominant)
                if distant:  self.turmoil_distant_var.set(distant)
                if coming:   self.turmoil_coming_var.set(coming)
                if current:  self.turmoil_current_var.set(current)
                if leaders_str:
                    for part in leaders_str.split(","):
                        if ":" in part:
                            party, leader = part.split(":", 1)
                            if party in self.turmoil_leader_vars:
                                self.turmoil_leader_vars[party].set(leader)
                if neutral_str:
                    for part in neutral_str.split(","):
                        if ":" in part:
                            party, count = part.split(":", 1)
                            if party in self.turmoil_neutral_vars:
                                try: self.turmoil_neutral_vars[party].set(int(count))
                                except: pass

            cursor.execute("""
                SELECT name, delegates FROM players_generations
                WHERE game_id = ? AND gen_num = ?
            """, (self.current_game_id, gen))
            for name, delegates_str in cursor.fetchall():
                if delegates_str and name in self.turmoil_delegate_vars:
                    for part in delegates_str.split(","):
                        if ":" in part:
                            party, count = part.split(":", 1)
                            if party in self.turmoil_delegate_vars[name]:
                                try: self.turmoil_delegate_vars[name][party].set(int(count))
                                except: pass

        conn.close()

    def render_player_entry(self):
        self.clear_content()

        frame_parent = tk.Frame(self.scroll_frame)
        frame_parent.pack(fill="both", expand=True)

        # -------------------------
        # Containers
        # -------------------------
        players_container = tk.Frame(frame_parent)
        players_container.pack(fill="both", expand=True)

        # Layout config (horizontal wrapping)
        max_cols = 3
        for c in range(max_cols):
            players_container.grid_columnconfigure(c, weight=1)

        # -------------------------
        # Expansion flags
        # -------------------------
        prelude_active = any("Prelude" in exp for exp in self.selected_expansions)
        colonies_active = "Colonies" in self.selected_expansions

        player_count = int(self.num_players)

        player_forms = []

        # Fetch options
        player_options = self.get_all_player_names()
        corp_options = self.get_all_corporations()
        prelude_options = self.get_all_preludes()
        colony_options = self.get_all_colonies() if colonies_active else []

        # -------------------------
        # Helper
        # -------------------------
        def destroy_widgets(widget_list):
            for w in widget_list:
                w.destroy()
            widget_list.clear()

        # =========================
        # PLAYER LOOP
        # =========================
        for i in range(player_count):
            frame = tk.LabelFrame(players_container, text=f"Player {i+1}")

            row = i // max_cols
            col = i % max_cols
            frame.grid(row=row, column=col, padx=10, pady=10, sticky="n")

            name_var = tk.StringVar()
            color_var = tk.StringVar()
            corp_var = tk.StringVar()
            cards_var = tk.IntVar()

            prelude1_var = tk.StringVar()
            prelude2_var = tk.StringVar()

            # Base Fields
            tk.Label(frame, text="Name").grid(row=0, column=0)
            ttk.Combobox(frame, textvariable=name_var, values=player_options, state="readonly").grid(row=0, column=1)

            tk.Label(frame, text="Color").grid(row=1, column=0)
            ttk.Combobox(
                frame,
                textvariable=color_var,
                values=["Red", "Blue", "Green", "Yellow", "Black"],
                state="readonly"
            ).grid(row=1, column=1)

            tk.Label(frame, text="Corporation").grid(row=3, column=0)
            ttk.Combobox(frame, textvariable=corp_var, values=corp_options, state="readonly").grid(row=3, column=1)

            tk.Label(frame, text="Cards Kept").grid(row=4, column=0)
            tk.Entry(frame, textvariable=cards_var).grid(row=4, column=1)

            current_row = 5

            # Prelude Fields
            if prelude_active:
                tk.Label(frame, text="Prelude 1").grid(row=current_row, column=0)
                ttk.Combobox(frame, textvariable=prelude1_var, values=prelude_options, state="readonly").grid(row=current_row, column=1)

                current_row += 1

                tk.Label(frame, text="Prelude 2").grid(row=current_row, column=0)
                ttk.Combobox(frame, textvariable=prelude2_var, values=prelude_options, state="readonly").grid(row=current_row, column=1)

                current_row += 1

            form_data = {
                "name": name_var,
                "color": color_var,
                "corp": corp_var,
                "cards": cards_var,
                "prelude1": prelude1_var,
                "prelude2": prelude2_var,
                "extra_preludes": [],        # StringVars for extra prelude slots
                "extra_prelude_widgets": [], # widgets to destroy on refresh
                "extra_corps": [],           # StringVars for additional corp slots (Merger)
                "extra_corp_widgets": [],    # widgets to destroy on refresh
                "colony": None,
                "colony_widgets": [],
                "base_row": current_row,     # first row after prelude2
                "frame": frame
            }

            # -------------------------
            # Extra prelude slots
            # Valley Trust (corp) → 1 extra; New Partners (prelude) → 1 more extra
            # Double Down + New Partners → 2 extra from New Partners
            # Merger (prelude) → 1 additional corp; Double Down + Merger → 2 additional corps
            # -------------------------
            def refresh_extra_preludes(form=form_data):
                if not prelude_active:
                    return
                corp = form["corp"].get()
                p1   = form["prelude1"].get() if form["prelude1"] else ""
                p2   = form["prelude2"].get() if form["prelude2"] else ""
                valley_trust = (corp == "Valley Trust")
                new_partners = (p1 == "New Partners" or p2 == "New Partners")
                double_down  = (p1 == "Double Down" or p2 == "Double Down")
                np_slots     = (2 if (new_partners and double_down) else (1 if new_partners else 0))
                extra_count  = (1 if valley_trust else 0) + np_slots

                old_vals = [v.get() for v in form["extra_preludes"]]
                destroy_widgets(form["extra_prelude_widgets"])
                form["extra_preludes"] = []

                base_row = form["base_row"]
                for idx in range(extra_count):
                    lbl = tk.Label(form["frame"], text=f"Prelude {3 + idx}")
                    lbl.grid(row=base_row + idx, column=0)
                    var = tk.StringVar(value=old_vals[idx] if idx < len(old_vals) else "")
                    combo = ttk.Combobox(form["frame"], textvariable=var,
                                         values=prelude_options, state="readonly")
                    combo.grid(row=base_row + idx, column=1)
                    var.trace_add("write", lambda *a, f=form: refresh_extra_corps(f))
                    form["extra_preludes"].append(var)
                    form["extra_prelude_widgets"].extend([lbl, combo])

                refresh_extra_corps(form)

            def refresh_extra_corps(form=form_data):
                p1    = form["prelude1"].get() if form["prelude1"] else ""
                p2    = form["prelude2"].get() if form["prelude2"] else ""
                all_p = [p1, p2] + [v.get() for v in form["extra_preludes"]]
                merger_count = all_p.count("Merger")
                double_down  = "Double Down" in all_p
                extra_count  = merger_count * (2 if double_down else 1)

                old_vals = [v.get() for v in form["extra_corps"]]
                destroy_widgets(form["extra_corp_widgets"])
                form["extra_corps"] = []

                corp_base = form["base_row"] + 6
                for idx in range(extra_count):
                    lbl = tk.Label(form["frame"], text=f"Additional Corp {idx + 1}")
                    lbl.grid(row=corp_base + idx, column=0)
                    var = tk.StringVar(value=old_vals[idx] if idx < len(old_vals) else "")
                    combo = ttk.Combobox(form["frame"], textvariable=var,
                                         values=corp_options, state="readonly")
                    combo.grid(row=corp_base + idx, column=1)
                    form["extra_corps"].append(var)
                    form["extra_corp_widgets"].extend([lbl, combo])

            # -------------------------
            # Dynamic Corp Handler
            # -------------------------
            def update_corp_fields(*args, form=form_data):
                refresh_extra_preludes(form)
                corp     = form["corp"].get()
                frame    = form["frame"]
                # Aridor colony goes below any extra preludes
                aridor_row = form["base_row"] + 2

                # ARIDOR
                if colonies_active and corp == "Aridor":
                    if form["colony"] is None:
                        label = tk.Label(frame, text="Additional Colony")
                        label.grid(row=aridor_row, column=0)
                        var = tk.StringVar()
                        combo = ttk.Combobox(frame, textvariable=var,
                                             values=colony_options, state="readonly")
                        combo.grid(row=aridor_row, column=1)
                        form["colony"] = var
                        form["colony_widgets"] = [label, combo]
                else:
                    destroy_widgets(form["colony_widgets"])
                    form["colony"] = None

            corp_var.trace_add("write", update_corp_fields)
            # New Partners adds an extra slot whenever it's selected as a prelude
            prelude1_var.trace_add("write", lambda *a, f=form_data: refresh_extra_preludes(f))
            prelude2_var.trace_add("write", lambda *a, f=form_data: refresh_extra_preludes(f))
            player_forms.append(form_data)

        # =========================
        # SAVE PLAYERS
        # =========================
        def save_players():
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            first_gen = 1

            for i, form in enumerate(player_forms):
                extra = [v.get() for v in form["extra_preludes"] if v.get().strip()]
                prelude3_val = ",".join(extra) if extra else None
                colony_val = form["colony"].get() if form["colony"] else None
                additional_corp_val = (
                    ",".join([v.get() for v in form["extra_corps"] if v.get().strip()]) or None
                )

                cursor.execute("""
                    INSERT INTO players_games (
                        game_id,
                        name,
                        color,
                        corporation,
                        cards_kept,
                        prelude1,
                        prelude2,
                        prelude3,
                        colony,
                        start_position,
                        additional_corp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    self.current_game_id,
                    form["name"].get(),
                    form["color"].get(),
                    form["corp"].get(),
                    form["cards"].get(),
                    form["prelude1"].get(),
                    form["prelude2"].get(),
                    prelude3_val,
                    colony_val,
                    i + 1,
                    additional_corp_val
                ))

                cursor.execute("""
                    INSERT INTO players_generations (
                        game_id,
                        gen_num,
                        name,
                        green_cards,
                        blue_cards,
                        red_cards,
                        tr,
                        trade_fleets,
                        colonies,
                        colonies_visited
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    self.current_game_id,
                    first_gen,
                    form["name"].get(),
                    0, 0, 0,
                    0, 0,
                    "", ""
                ))

            conn.commit()
            conn.close()

            self.render_generation_entry()

        # -------------------------
        # Save Button (always visible)
        # -------------------------
        tk.Button(frame_parent, text="Save Players", command=save_players).pack(pady=10)

    def render_generation_entry(self):
        self.clear_content()

        gen = self.current_gen_index + 1
        self.gen_label.config(text=f"Generation {gen}")

        # -------------------------
        # Main container
        # -------------------------
        frame = tk.Frame(self.scroll_frame)
        frame.pack(fill="both", expand=True)

        # -------------------------
        # Notebook (Tabs)
        # -------------------------
        notebook = ttk.Notebook(frame)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Expansion flags
        colonies_active = "Colonies" in self.selected_expansions
        venus_active = "Venus Next" in self.selected_expansions

        # =========================
        # TAB 1: TR + GLOBALS
        # =========================
        tab1 = tk.Frame(notebook)
        notebook.add(tab1, text="TR & Globals")

        # -------------------------
        # End Time
        # -------------------------
        time_frame = tk.Frame(tab1)
        time_frame.pack(pady=5)

        tk.Label(time_frame, text="End Time").pack(side="left")

        self.end_time_var = tk.StringVar()

        tk.Entry(time_frame, textvariable=self.end_time_var, width=10).pack(side="left", padx=5)

        # -------------------------
        # Global Parameters
        # -------------------------
        globals_frame = tk.LabelFrame(tab1, text="Global Parameters")
        globals_frame.pack(fill="x", padx=10, pady=10)

        def build_param_row(parent, label):
            row = tk.Frame(parent)
            row.pack(fill="x", pady=5)

            tk.Label(row, text=label, width=15, anchor="w").pack(side="left")

            value_var = tk.IntVar(value=0)
            entry = tk.Entry(row, textvariable=value_var, width=6)
            entry.pack(side="right", padx=5)

            max_var = tk.BooleanVar()
            chk = tk.Checkbutton(row, text="Max", variable=max_var)
            chk.pack(side="right")

            # Track permanent max state
            locked = {"value": False}

            def apply_locked_style():
                entry.config(
                    state="disabled",
                    disabledbackground="#333",
                    disabledforeground="white"
                )

            def toggle():
                # Prevent unchecking if locked
                if locked["value"]:
                    max_var.set(True)
                    return

                if max_var.get():
                    apply_locked_style()
                else:
                    entry.config(state="normal")

            chk.config(command=toggle)

            return value_var, max_var, entry, locked, apply_locked_style

        self.temp_var, self.temp_max, self.temp_entry, self.temp_locked, self.temp_style = build_param_row(globals_frame, "Temperature")
        self.oxygen_var, self.oxygen_max, self.oxygen_entry, self.oxygen_locked, self.oxygen_style = build_param_row(globals_frame, "Oxygen")
        self.oceans_var, self.oceans_max, self.oceans_entry, self.oceans_locked, self.oceans_style = build_param_row(globals_frame, "Oceans")

        if venus_active:
            self.venus_var, self.venus_max, self.venus_entry, self.venus_locked, self.venus_style = build_param_row(globals_frame, "Venus")
        else:
            self.venus_var = self.venus_max = self.venus_entry = self.venus_locked = self.venus_style = None

        # -------------------------
        # Terraform Ratings
        # -------------------------
        tr_frame = tk.LabelFrame(tab1, text="Terraform Rating")
        tr_frame.pack(fill="x", padx=10, pady=10)

        self.tr_vars = {}
        self.fleet_vars = {}

        players = self.get_players_in_game()
        player_color_names = self.get_player_colors_in_game()

        # Load available cards
        self.load_cards_by_type(self.selected_expansions)

        # Track cards played THIS generation (Prelude type = Board of Directors preludes)
        self.cards_played = {
            p: {"Automated": [], "Action/Effect": [], "Event": [], "Prelude": []}
            for p in players
        }

        # Which players have Board of Directors → can play extra preludes each gen
        conn_bod = sqlite3.connect(DB_NAME)
        cur_bod  = conn_bod.cursor()
        cur_bod.execute("""
            SELECT name FROM players_games
            WHERE game_id = ?
              AND (prelude1 = 'Board of Directors'
                OR prelude2 = 'Board of Directors'
                OR prelude3 LIKE '%Board of Directors%')
        """, (self.current_game_id,))
        self.bod_players = {r[0] for r in cur_bod.fetchall()}
        conn_bod.close()

        for player in players:
            row = tk.Frame(tr_frame)
            row.pack(pady=4, fill="x")

            pfg = PLAYER_LABEL_COLORS.get(player_color_names.get(player, ""), "#000000")
            tk.Label(row, text=player, width=15, anchor="w", fg=pfg).pack(side="left")

            tr_var = tk.IntVar(value=20)
            tk.Entry(row, textvariable=tr_var, width=6).pack(side="left", padx=5)

            self.tr_vars[player] = tr_var

            # Trade fleets if colonies active
            if colonies_active:
                fleet_var = tk.IntVar(value=0)
                tk.Entry(row, textvariable=fleet_var, width=5).pack(side="left", padx=5)
                tk.Label(row, text="fleets").pack(side="left")
                self.fleet_vars[player] = fleet_var

        # =========================
        # TAB 2: MILESTONES / AWARDS
        # =========================
        tab2 = tk.Frame(notebook)
        notebook.add(tab2, text="Milestones & Awards")

        players = self.get_players_in_game()
        milestone_options = self.get_map_milestones()
        award_options = self.get_map_awards()

        container = tk.Frame(tab2)
        container.pack(pady=10)

        left = tk.Frame(container)
        left.pack(side="left", padx=20)

        right = tk.Frame(container)
        right.pack(side="left", padx=20)

        # -------------------------
        # Lists
        # -------------------------
        milestone_list = tk.Listbox(left, width=25)
        milestone_list.pack()

        award_list = tk.Listbox(right, width=25)
        award_list.pack()

        def refresh_lists():
            milestone_list.delete(0, tk.END)
            award_list.delete(0, tk.END)

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            # milestones
            cursor.execute("""
                SELECT milestone_name, funded_by
                FROM funded_milestones
                WHERE game_id = ? AND generation <= ?
            """, (self.current_game_id, self.current_gen_index + 1))

            for name, player in cursor.fetchall():
                milestone_list.insert(tk.END, f"{name} - {player}")

            # awards
            cursor.execute("""
                SELECT award_name, funded_by
                FROM funded_awards
                WHERE game_id = ? AND generation <= ?
            """, (self.current_game_id, self.current_gen_index + 1))

            for name, player in cursor.fetchall():
                award_list.insert(tk.END, f"{name} - {player}")

            conn.close()

        # -------------------------
        # Add Entry
        # -------------------------
        def add_entry(is_milestone=True):
            popup = tk.Toplevel(self.root)

            name_var = tk.StringVar()
            player_var = tk.StringVar()

            ttk.Combobox(
                popup,
                textvariable=name_var,
                values=milestone_options if is_milestone else award_options,
                state="readonly"
            ).pack()

            ttk.Combobox(
                popup,
                textvariable=player_var,
                values=players,
                state="readonly"
            ).pack()

            def save():
                conn = sqlite3.connect(DB_NAME)
                cursor = conn.cursor()

                table = "funded_milestones" if is_milestone else "funded_awards"
                column = "milestone_name" if is_milestone else "award_name"

                cursor.execute(f"""
                    INSERT INTO {table} (game_id, {column}, funded_by, generation)
                    VALUES (?, ?, ?, ?)
                """, (
                    self.current_game_id,
                    name_var.get(),
                    player_var.get(),
                    self.current_gen_index + 1
                ))

                conn.commit()
                conn.close()
                popup.destroy()
                refresh_lists()

            tk.Button(popup, text="Save", command=save).pack()

        # -------------------------
        # Buttons (horizontal)
        # -------------------------
        tk.Button(left, text="Add Milestone", command=lambda: add_entry(True)).pack(pady=5)
        tk.Button(right, text="Add Award", command=lambda: add_entry(False)).pack(pady=5)

        refresh_lists()

        # =========================
        # TAB 3: COLONIES
        # =========================
        if colonies_active:
            tab3 = tk.Frame(notebook)
            notebook.add(tab3, text="Colonies")

            players = self.get_players_in_game()
            colonies = self.selected_colonies

            self.colony_count_vars = {}
            self.colony_visit_vars = {}

            # Header
            tk.Label(tab3, text="Colony", width=15).grid(row=0, column=0)
            tk.Label(tab3, text="Visited By", width=12).grid(row=0, column=1)

            for i, player in enumerate(players):
                pfg = PLAYER_LABEL_COLORS.get(player_color_names.get(player, ""), "#000000")
                tk.Label(tab3, text=player, fg=pfg).grid(row=0, column=i+2)

            for r, colony in enumerate(colonies):
                tk.Label(tab3, text=colony).grid(row=r+1, column=0)

                # --- Visited dropdown ---
                visit_var = tk.StringVar()
                ttk.Combobox(
                    tab3,
                    textvariable=visit_var,
                    values=[""] + players,
                    width=10,
                    state="readonly"
                ).grid(row=r+1, column=1)

                self.colony_visit_vars[colony] = visit_var

                # --- Colony counts ---
                self.colony_count_vars[colony] = {}

                for c, player in enumerate(players):
                    var = tk.IntVar(value=0)
                    tk.Entry(tab3, textvariable=var, width=5).grid(row=r+1, column=c+2)
                    self.colony_count_vars[colony][player] = var

        # =========================
        # TAB 4: CARDS
        # =========================
        tab4 = tk.Frame(notebook)
        notebook.add(tab4, text="Cards")

        players = self.get_players_in_game()

        # Ensure cards are loaded
        self.load_cards_by_type(self.selected_expansions)

        # Load current generation state into memory
        self.load_cards_for_generation()

        # -------------------------
        # Scrollable horizontal layout
        # -------------------------
        container = tk.Frame(tab4)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        canvas = tk.Canvas(container)
        h_scroll = ttk.Scrollbar(container, orient="horizontal", command=canvas.xview)
        v_scroll = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)

        scroll_frame = tk.Frame(canvas)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        # Pack canvas and scrollbars properly
        canvas.pack(side="left", fill="both", expand=True)
        v_scroll.pack(side="right", fill="y")
        h_scroll.pack(side="bottom", fill="x")

        # Add mousewheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", on_mousewheel)

        # -------------------------
        # Helper: Get color
        # -------------------------
        def get_color(card_type):
            return {
                "Automated": "#3cb043",     # green
                "Action/Effect": "#3a86ff", # blue
                "Event": "#ff595e"          # red
            }.get(card_type, "white")

        # -------------------------
        # Helper: Build card section
        # -------------------------
        def build_card_section(parent, player, card_type):

            frame = tk.LabelFrame(parent, text=card_type, bg="#222", fg="white")
            frame.pack(padx=5, pady=5, fill="both", expand=True)

            # Scrollable list
            listbox = tk.Listbox(frame, height=10, bg="#111", fg="white")
            listbox.pack(fill="both", expand=True)

            # -------------------------
            # Refresh list
            # -------------------------
            def refresh_list():
                listbox.delete(0, tk.END)

                conn = sqlite3.connect(DB_NAME)
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT card, generation
                    FROM players_cards
                    WHERE game_number = ?
                    AND player = ?
                    AND type = ?
                    AND generation <= ?
                    ORDER BY generation DESC
                """, (
                    self.game_number,
                    player,
                    card_type,
                    self.current_gen_index + 1
                ))

                for card, gen in cursor.fetchall():
                    listbox.insert(tk.END, f"G{gen}: {card}")

                conn.close()

            # -------------------------
            # Add card popup
            # -------------------------
            def add_card():
                popup = tk.Toplevel(self.root)
                popup.title(f"{player} - Add {card_type}")

                card_var = tk.StringVar()

                combo = AutocompleteCombobox(popup, textvariable=card_var, width=35)
                combo.set_completion_list(self.cards_by_type[card_type])
                combo.pack(pady=10, padx=10)

                def save():
                    card_name = card_var.get().strip()
                    if not card_name:
                        return

                    # Add to in-memory structure
                    self.cards_played[player][card_type].append(card_name)

                    # Immediately save to database
                    conn = sqlite3.connect(DB_NAME)
                    cursor = conn.cursor()

                    gen = self.current_gen_index + 1

                    cursor.execute("""
                        INSERT INTO players_cards (game_number, player, card, generation, type)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        self.game_number,
                        player,
                        card_name,
                        gen,
                        card_type
                    ))

                    conn.commit()
                    conn.close()

                    popup.destroy()
                    refresh_list()

                tk.Button(popup, text="Add", command=save).pack(pady=5)

            # -------------------------
            # Remove selected card
            # -------------------------
            def remove_card():
                selection = listbox.curselection()
                if not selection:
                    return

                selected = listbox.get(selection[0])

                # Format: "G3: Card Name"
                try:
                    gen_str, card_name = selected.split(": ", 1)
                    gen = int(gen_str.replace("G", ""))
                except:
                    return

                # Only allow removing from CURRENT generation
                if gen != self.current_gen_index + 1:
                    return

                # Remove from in-memory
                if card_name in self.cards_played[player][card_type]:
                    self.cards_played[player][card_type].remove(card_name)

                # Remove from database
                conn = sqlite3.connect(DB_NAME)
                cursor = conn.cursor()

                cursor.execute("""
                    DELETE FROM players_cards
                    WHERE game_number = ? AND player = ? AND card = ? AND generation = ?
                """, (
                    self.game_number,
                    player,
                    card_name,
                    self.current_gen_index + 1
                ))

                conn.commit()
                conn.close()

                refresh_list()

            # Buttons
            btn_frame = tk.Frame(frame)
            btn_frame.pack(pady=5)

            tk.Button(btn_frame, text=f"Add", bg=get_color(card_type),
                    command=add_card).pack(side="left", padx=2)

            tk.Button(btn_frame, text="Remove", command=remove_card)\
                .pack(side="left", padx=2)

            refresh_list()

        # -------------------------
        # Build player columns
        # -------------------------
        prelude_options_gen = self.get_all_preludes()

        def build_prelude_section(parent, player):
            """Preludes played via Board of Directors — recorded in players_cards."""
            frame = tk.LabelFrame(parent, text="Preludes (Board of Directors)",
                                  bg="#330030", fg="white")
            frame.pack(padx=5, pady=5, fill="both", expand=True)

            listbox = tk.Listbox(frame, height=6, bg="#220020", fg="white")
            listbox.pack(fill="both", expand=True)

            def refresh_list():
                listbox.delete(0, tk.END)
                conn2 = sqlite3.connect(DB_NAME)
                cur2  = conn2.cursor()
                cur2.execute("""
                    SELECT card, generation FROM players_cards
                    WHERE game_number=? AND player=? AND type='Prelude'
                      AND generation<=?
                    ORDER BY generation DESC
                """, (self.game_number, player, self.current_gen_index + 1))
                for card, gen in cur2.fetchall():
                    listbox.insert(tk.END, f"G{gen}: {card}")
                conn2.close()

            def add_prelude():
                popup = tk.Toplevel(self.root)
                popup.title(f"{player} – Play Prelude")
                var = tk.StringVar()
                combo = AutocompleteCombobox(popup, textvariable=var, width=35)
                combo.set_completion_list(prelude_options_gen)
                combo.pack(pady=10, padx=10)

                def save():
                    name = var.get().strip()
                    if not name:
                        return
                    self.cards_played[player]["Prelude"].append(name)
                    conn2 = sqlite3.connect(DB_NAME)
                    cur2  = conn2.cursor()
                    cur2.execute("""
                        INSERT INTO players_cards (game_number, player, card, generation, type)
                        VALUES (?, ?, ?, ?, 'Prelude')
                    """, (self.game_number, player, name, self.current_gen_index + 1))
                    conn2.commit(); conn2.close()
                    popup.destroy(); refresh_list()

                tk.Button(popup, text="Add", command=save).pack(pady=5)

            def remove_prelude():
                sel = listbox.curselection()
                if not sel:
                    return
                text = listbox.get(sel[0])
                try:
                    gen_str, card_name = text.split(": ", 1)
                    gen = int(gen_str.replace("G", ""))
                except Exception:
                    return
                if gen != self.current_gen_index + 1:
                    return
                if card_name in self.cards_played[player]["Prelude"]:
                    self.cards_played[player]["Prelude"].remove(card_name)
                conn2 = sqlite3.connect(DB_NAME)
                cur2  = conn2.cursor()
                cur2.execute("""
                    DELETE FROM players_cards
                    WHERE game_number=? AND player=? AND card=? AND generation=? AND type='Prelude'
                """, (self.game_number, player, card_name, self.current_gen_index + 1))
                conn2.commit(); conn2.close(); refresh_list()

            btn_frame = tk.Frame(frame)
            btn_frame.pack(pady=4)
            tk.Button(btn_frame, text="Add",    bg="#990096", fg="white",
                      command=add_prelude).pack(side="left", padx=2)
            tk.Button(btn_frame, text="Remove", command=remove_prelude).pack(side="left", padx=2)
            refresh_list()

        for i, player in enumerate(players):
            col = tk.Frame(scroll_frame)
            col.pack(side="left", padx=10, pady=10, anchor="n")

            tk.Label(col, text=player, font=("Arial", 12, "bold"))\
                .pack(pady=5)

            build_card_section(col, player, "Automated")
            build_card_section(col, player, "Action/Effect")
            build_card_section(col, player, "Event")

            if hasattr(self, "bod_players") and player in self.bod_players:
                build_prelude_section(col, player)

        # Update scroll region after building content
        self.root.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        # =========================
        # TAB 5: BOARD
        # =========================
        tab_board = tk.Frame(notebook)
        notebook.add(tab_board, text="Board")

        gen = self.current_gen_index + 1
        map_id = self.get_map_id()
        radius = 5 if map_id == 2 else 4
        size = None

        # Main frame split into left panel and canvas
        board_frame = tk.Frame(tab_board)
        board_frame.pack(fill="both", expand=True)

        left_panel = tk.Frame(board_frame, width=200)
        left_panel.pack(side="left", fill="y", padx=5)

        canvas = tk.Canvas(board_frame, bg="#1e1e1e")
        canvas.pack(side="right", fill="both", expand=True)

        # State variables
        hex_lookup = {}
        owner_dots = {}
        current_tile = tk.StringVar(value="")
        current_player = tk.StringVar(value="")
        current_special = tk.StringVar(value="")
        player_colors = {}
        hex_size = 10  # Will be updated in draw_board

        # Get players and their colors
        board_players = self.get_players_in_game()
        for player in board_players:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM players_games WHERE game_id = ? AND name = ?",
                          (self.current_game_id, player))
            row = cursor.fetchone()
            if row:
                color_value = row[0] or "White"
                player_colors[player] = PLAYER_COLOR_MAP.get(color_value, color_value)
            conn.close()

        # Status bar
        status_var = tk.StringVar(value="Tile=None | Player=None")
        
        def update_status():
            tile = current_tile.get() or "None"
            player = current_player.get() or "None"
            status_var.set(f"Tile={tile} | Player={player}")

        # ===== Hex geometry =====
        def hex_center(item):
            coords = canvas.coords(item)
            xs = coords[0::2]
            ys = coords[1::2]
            return sum(xs)/6, sum(ys)/6

        def get_tile_item(x, y):
            # Prefer direct overlapping tile face and fall back to closest
            overlapping = canvas.find_overlapping(x, y, x, y)
            for item in overlapping:
                if item in hex_lookup:
                    return item
            nearest = canvas.find_closest(x, y)
            if nearest and nearest[0] in hex_lookup:
                return nearest[0]
            return None

        # ===== Draw board =====
        def draw_board():
            nonlocal hex_size
            canvas.delete("all")
            hex_lookup.clear()
            owner_dots.clear()

            canvas.update_idletasks()
            w = canvas.winfo_width()
            h = canvas.winfo_height()

            if w <= 1 or h <= 1:
                return

            effective_w = w * 0.9
            effective_h = h * 0.9
            hex_size = min(effective_w / ((2*radius + 1) * math.sqrt(3)), effective_h / ((2*radius + 1) * 1.5))
            if hex_size <= 0:
                hex_size = 10
            
            cx, cy = w / 2, h / 2

            for q in range(-radius, radius+1):
                r1 = max(-radius, -q-radius)
                r2 = min(radius, -q+radius)

                for rr in range(r1, r2+1):
                    x = hex_size * math.sqrt(3) * (q + rr/2) + cx
                    y = hex_size * 1.5 * rr + cy
                    
                    pts = []
                    for i in range(6):
                        angle = math.radians(60*i - 30)
                        pts.extend([
                            x + hex_size * math.cos(angle),
                            y + hex_size * math.sin(angle)
                        ])
                    
                    poly = canvas.create_polygon(
                        pts,
                        outline="white",
                        fill="#333",
                        width=2,
                        tags=("tile",)
                    )
                    hex_lookup[poly] = (q, rr)

        # ===== Load tiles =====
        def load_tiles():
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT q, r, tile_type, owner
                FROM tiles_generations
                WHERE game_number = ? AND generation = ?
            """, (self.game_number, gen))

            rows = cursor.fetchall()
            conn.close()

            dot_radius = (hex_size if hex_size is not None else 15) * 0.25  # Scale dot size with hex size

            for item, (q, r) in hex_lookup.items():
                for rq, rr, tile, owner in rows:
                    if q == rq and r == rr:
                        if tile not in ("Reserved", "Nomad"):
                            canvas.itemconfig(item, fill=TILE_COLORS.get(tile, "#333"))

                        if tile == "Nomad":
                            x, y = hex_center(item)
                            owner_dots[item] = canvas.create_rectangle(
                                x - dot_radius, y - dot_radius, x + dot_radius, y + dot_radius,
                                fill="#FFD700", outline=""
                            )
                        elif owner and owner in player_colors:
                            x, y = hex_center(item)
                            owner_dots[item] = canvas.create_oval(
                                x - dot_radius, y - dot_radius, x + dot_radius, y + dot_radius,
                                fill=player_colors[owner], outline=""
                            )

        # ===== Click handler =====
        def handle_click(event):
            x = canvas.canvasx(event.x)
            y = canvas.canvasy(event.y)
            item = get_tile_item(x, y)
            if item is None:
                return

            tile = current_tile.get().strip()
            if not tile or tile == "None":
                return

            is_reserved = (tile == "Reserved")
            is_nomad = (tile == "Nomad")
            if not is_reserved and not is_nomad and tile not in TILE_COLORS:
                return

            q, r = hex_lookup[item]
            if not is_reserved and not is_nomad:
                canvas.itemconfig(item, fill=TILE_COLORS[tile])

            if item in owner_dots:
                canvas.delete(owner_dots[item])
                del owner_dots[item]

            dr = (hex_size if hex_size is not None else 15) * 0.25
            if is_nomad:
                x, y = hex_center(item)
                owner_dots[item] = canvas.create_rectangle(
                    x - dr, y - dr, x + dr, y + dr,
                    fill="#FFD700", outline=""
                )
            else:
                player = current_player.get().strip()
                if tile != "Ocean" and player and player != "None" and player in player_colors:
                    x, y = hex_center(item)
                    owner_dots[item] = canvas.create_oval(
                        x - dr, y - dr, x + dr, y + dr,
                        fill=player_colors[player], outline=""
                    )

            player = current_player.get().strip()
            owner_to_save = None if is_nomad else (player if player else None)
            save_tile(q, r, tile, owner_to_save, current_special.get())

        def erase_tile(event):
            x = canvas.canvasx(event.x)
            y = canvas.canvasy(event.y)
            item = get_tile_item(x, y)
            if item is None:
                return

            q, r = hex_lookup[item]
            canvas.itemconfig(item, fill="#333")

            if item in owner_dots:
                canvas.delete(owner_dots[item])
                del owner_dots[item]

            delete_tile(q, r)

        canvas.bind("<Button-1>", handle_click)
        canvas.bind("<Button-3>", erase_tile)

        # Bind to redraw on canvas resize
        def on_canvas_resize(event):
            draw_board()
            load_tiles()
        
        canvas.bind("<Configure>", on_canvas_resize)

        # ===== Database operations =====
        def save_tile(q, r, tile_type, owner, special):
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO tiles_generations
                (game_number, generation, q, r, tile_type, special_type, owner)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (self.game_number, gen, q, r, tile_type, special, owner))

            conn.commit()
            conn.close()

        def delete_tile(q, r):
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM tiles_generations
                WHERE game_number = ? AND generation = ? AND q = ? AND r = ?
            """, (self.game_number, gen, q, r))

            conn.commit()
            conn.close()

        # ===== Left panel controls =====
        tk.Label(left_panel, text="Tiles", font=("Arial", 10, "bold")).pack(pady=5)

        for tile in TILE_COLORS:
            tk.Button(
                left_panel,
                text=tile,
                bg=TILE_COLORS[tile],
                width=18,
                command=lambda t=tile: (current_tile.set(t), update_status())
            ).pack(pady=2)

        tk.Button(
            left_panel,
            text="Reserve",
            bg="#555555",
            fg="white",
            width=18,
            command=lambda: (current_tile.set("Reserved"), update_status())
        ).pack(pady=2)

        tk.Button(
            left_panel,
            text="Nomad",
            bg="#997700",
            fg="white",
            width=18,
            command=lambda: (current_tile.set("Nomad"), update_status())
        ).pack(pady=2)

        tk.Label(left_panel, text="Players", font=("Arial", 10, "bold")).pack(pady=10)

        for player in board_players:
            row = tk.Frame(left_panel)
            row.pack(pady=2)

            dot = tk.Canvas(row, width=16, height=16, bg=left_panel.cget("bg"), highlightthickness=0)
            color_value = player_colors.get(player, "White")
            dot_color = PLAYER_COLOR_MAP.get(color_value, color_value if color_value else "white")
            dot.create_oval(2, 2, 14, 14, fill=dot_color)
            dot.pack(side="left")

            tk.Button(
                row,
                text=player,
                width=12,
                command=lambda p=player: (current_player.set(p), update_status())
            ).pack(side="left")

        tk.Label(left_panel, text="Special Tile", font=("Arial", 10, "bold")).pack(pady=8)

        special_var = tk.StringVar()
        special_menu = ttk.Combobox(
            left_panel,
            textvariable=special_var,
            values=SPECIAL_TILES,
            width=18,
            state="readonly"
        )
        special_menu.pack()
        special_menu.bind("<<ComboboxSelected>>", lambda e: current_special.set(special_var.get()))

        # Status bar
        status_label = tk.Label(tab_board, textvariable=status_var, anchor="w", font=("Arial", 9))
        status_label.pack(fill="x", padx=5, pady=2)

        # Draw and load after UI is set up
        def initial_draw():
            self.root.update_idletasks()
            draw_board()
            load_tiles()
        
        self.root.after(100, initial_draw)

        # =========================
        # TAB: TURMOIL
        # =========================
        if "Turmoil" in self.selected_expansions:
            tab_tur = tk.Frame(notebook)
            notebook.add(tab_tur, text="Turmoil")

            distant_opts  = self.get_distant_events()
            current_opts  = self.get_current_events()
            party_options = ["None", "Neutral"] + players
            turmoil_players = players

            # ---- Global Events ----
            ge_frame = tk.LabelFrame(tab_tur, text="Global Events")
            ge_frame.pack(fill="x", padx=10, pady=(10, 5))

            self.turmoil_distant_var = tk.StringVar()
            self.turmoil_coming_var  = tk.StringVar()
            self.turmoil_current_var = tk.StringVar()

            for col, (label, var, opts) in enumerate([
                ("Distant Event",  self.turmoil_distant_var,  distant_opts),
                ("Coming Event",   self.turmoil_coming_var,   current_opts),
                ("Current Event",  self.turmoil_current_var,  current_opts),
            ]):
                tk.Label(ge_frame, text=label).grid(row=0, column=col, padx=10, pady=2)
                ttk.Combobox(ge_frame, textvariable=var, values=[""] + opts,
                             width=28, state="readonly").grid(row=1, column=col, padx=10, pady=4)

            # ---- Turmoil ----
            tur_frame = tk.LabelFrame(tab_tur, text="Turmoil")
            tur_frame.pack(fill="x", padx=10, pady=5)

            self.turmoil_ruling_var    = tk.StringVar()
            self.turmoil_chairman_var  = tk.StringVar()
            self.turmoil_dominant_var  = tk.StringVar()

            party_list = [""] + PARTIES
            for col, (label, var, opts) in enumerate([
                ("Ruling Party",   self.turmoil_ruling_var,   party_list),
                ("Chairman",       self.turmoil_chairman_var,  [""] + party_options),
                ("Dominant Party", self.turmoil_dominant_var,  party_list),
            ]):
                tk.Label(tur_frame, text=label).grid(row=0, column=col, padx=10, pady=2)
                ttk.Combobox(tur_frame, textvariable=var, values=opts,
                             width=18, state="readonly").grid(row=1, column=col, padx=10, pady=4)

            # ---- Delegate table ----
            del_frame = tk.Frame(tab_tur)
            del_frame.pack(fill="x", padx=10, pady=5)

            self.turmoil_leader_vars  = {}
            self.turmoil_neutral_vars = {}
            self.turmoil_delegate_vars = {}

            # Column headers
            tk.Label(del_frame, text="", width=12).grid(row=0, column=0, sticky="w")
            for ci, party in enumerate(PARTIES):
                tk.Label(del_frame, text=party, font=("Arial", 9, "bold"), width=12).grid(
                    row=0, column=ci + 1, padx=3)

            # Party leader row
            tk.Label(del_frame, text="Party Leader", width=12, anchor="w").grid(row=1, column=0, sticky="w")
            for ci, party in enumerate(PARTIES):
                var = tk.StringVar(value="None")
                self.turmoil_leader_vars[party] = var
                ttk.Combobox(del_frame, textvariable=var, values=party_options,
                             width=10, state="readonly").grid(row=1, column=ci + 1, padx=3, pady=2)

            # Neutral row
            tk.Label(del_frame, text="Neutral", width=12, anchor="w").grid(row=2, column=0, sticky="w")
            for ci, party in enumerate(PARTIES):
                var = tk.IntVar(value=0)
                self.turmoil_neutral_vars[party] = var
                tk.Entry(del_frame, textvariable=var, width=5).grid(row=2, column=ci + 1, padx=3, pady=2)

            # Player rows
            for ri, player in enumerate(turmoil_players):
                pfg = PLAYER_LABEL_COLORS.get(player_color_names.get(player, ""), "#000000")
                tk.Label(del_frame, text=player, width=12, anchor="w", fg=pfg).grid(
                    row=ri + 3, column=0, sticky="w")
                self.turmoil_delegate_vars[player] = {}
                for ci, party in enumerate(PARTIES):
                    var = tk.IntVar(value=0)
                    self.turmoil_delegate_vars[player][party] = var
                    tk.Entry(del_frame, textvariable=var, width=5).grid(
                        row=ri + 3, column=ci + 1, padx=3, pady=2)

        # =========================
        # Reorder tabs
        # =========================
        _tab_map = {notebook.tab(tid, "text"): notebook.nametowidget(tid)
                    for tid in notebook.tabs()}
        for widget in _tab_map.values():
            notebook.forget(widget)
        for name in ["TR & Globals", "Board", "Milestones & Awards",
                     "Colonies", "Turmoil", "Cards"]:
            if name in _tab_map:
                notebook.add(_tab_map[name], text=name)

        # =========================
        # Navigation Buttons
        # =========================
        is_last = (self.current_gen_index + 1) >= self.total_generations

        nav_frame = tk.Frame(frame)
        nav_frame.pack(pady=10)

        tk.Button(nav_frame, text="< Previous", command=self.prev_generation).pack(side="left", padx=5)
        tk.Button(nav_frame,
                  text="Endgame" if is_last else "Next >",
                  command=self.next_or_endgame).pack(side="left", padx=5)

        self.load_previous_generation_defaults()


    def get_players_in_game(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name FROM players_games
            WHERE game_id = ?
            ORDER BY start_position
        """, (self.current_game_id,))

        players = [row[0] for row in cursor.fetchall()]

        conn.close()
        return players

    def build_board_tab(self, notebook, players, radius, table_name, generation=None):
        tab_board = tk.Frame(notebook)
        notebook.add(tab_board, text="Board")

        board_frame = tk.Frame(tab_board)
        board_frame.pack(fill="both", expand=True)

        left_panel = tk.Frame(board_frame, width=200)
        left_panel.pack(side="left", fill="y", padx=5)

        canvas = tk.Canvas(board_frame, bg="#1e1e1e")
        canvas.pack(side="right", fill="both", expand=True)

        hex_lookup = {}
        owner_dots = {}
        current_tile = tk.StringVar(value="")
        current_player = tk.StringVar(value="")
        current_special = tk.StringVar(value="")
        player_colors = {}

        for player in players:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM players_games WHERE game_id = ? AND name = ?",
                          (self.current_game_id, player))
            row = cursor.fetchone()
            if row:
                color_value = row[0] or "White"
                player_colors[player] = PLAYER_COLOR_MAP.get(color_value, color_value)
            else:
                player_colors[player] = "white"
            conn.close()

        status_var = tk.StringVar(value="Tile=None | Player=None")

        def update_status():
            tile = current_tile.get() or "None"
            player = current_player.get() or "None"
            status_var.set(f"Tile={tile} | Player={player}")

        def hex_center(item):
            coords = canvas.coords(item)
            xs = coords[0::2]
            ys = coords[1::2]
            return sum(xs)/6, sum(ys)/6

        def get_tile_item(x, y):
            best_item = None
            best_dist = float("inf")
            for item in hex_lookup:
                coords = canvas.coords(item)
                if not coords:
                    continue
                cx = sum(coords[0::2]) / 6
                cy = sum(coords[1::2]) / 6
                d = (cx - x)**2 + (cy - y)**2
                if d < best_dist:
                    best_dist = d
                    best_item = item

            if best_item is not None and best_dist < (HEX_SIZE * 1.2)**2:
                return best_item

            overlapping = canvas.find_overlapping(x, y, x, y)
            for item in overlapping:
                if item in hex_lookup:
                    return item

            nearest = canvas.find_closest(x, y)
            if nearest and nearest[0] in hex_lookup:
                return nearest[0]
            return None

        def draw_board():
            canvas.delete("all")
            hex_lookup.clear()

            for q in range(-radius, radius+1):
                r1 = max(-radius, -q-radius)
                r2 = min(radius, -q+radius)

                for rr in range(r1, r2+1):
                    x, y = self.hex_to_pixel(q, rr, radius)
                    poly = canvas.create_polygon(
                        self.hex_points(x, y),
                        outline="white",
                        fill="#333",
                        width=2,
                        tags=("tile",)
                    )
                    hex_lookup[poly] = (q, rr)

        def load_tiles():
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            if generation is None:
                cursor.execute(f"""
                    SELECT q, r, tile_type, owner
                    FROM {table_name}
                    WHERE game_number = ?
                """, (self.game_number,))
            else:
                cursor.execute(f"""
                    SELECT q, r, tile_type, owner
                    FROM {table_name}
                    WHERE game_number = ? AND generation = ?
                """, (self.game_number, generation))

            rows = cursor.fetchall()
            conn.close()

            for item, (q, r) in hex_lookup.items():
                for rq, rr, tile, owner in rows:
                    if q == rq and r == rr:
                        canvas.itemconfig(item, fill=TILE_COLORS.get(tile, "#333"))

                        if owner and owner in player_colors:
                            x, y = hex_center(item)
                            dot = canvas.create_oval(
                                x-6, y-6, x+6, y+6,
                                fill=player_colors.get(owner, "white"),
                                outline=""
                            )
                            owner_dots[item] = dot

        def handle_click(event):
            item = get_tile_item(event.x, event.y)
            if item is None:
                return

            tile = current_tile.get().strip()
            if not tile or tile == "None":
                return

            if tile not in TILE_COLORS:
                return

            q, r = hex_lookup[item]
            canvas.itemconfig(item, fill=TILE_COLORS[tile])

            if item in owner_dots:
                canvas.delete(owner_dots[item])
                del owner_dots[item]

            player = current_player.get().strip()
            if tile != "Ocean" and player and player != "None" and player in player_colors:
                x, y = hex_center(item)
                dot = canvas.create_oval(
                    x-6, y-6, x+6, y+6,
                    fill=player_colors[player],
                    outline=""
                )
                owner_dots[item] = dot

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            if generation is None:
                cursor.execute(f"""
                    INSERT OR REPLACE INTO {table_name}
                    (game_number, q, r, tile_type, special_type, owner)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (self.game_number, q, r, tile, current_special.get(), player if player else None))
            else:
                cursor.execute(f"""
                    INSERT OR REPLACE INTO {table_name}
                    (game_number, generation, q, r, tile_type, special_type, owner)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (self.game_number, generation, q, r, tile, current_special.get(), player if player else None))

            conn.commit()
            conn.close()

        def erase_tile(event):
            item = get_tile_item(event.x, event.y)
            if item is None:
                return

            q, r = hex_lookup[item]
            canvas.itemconfig(item, fill="#333")

            if item in owner_dots:
                canvas.delete(owner_dots[item])
                del owner_dots[item]

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            if generation is None:
                cursor.execute(f"""
                    DELETE FROM {table_name}
                    WHERE game_number = ? AND q = ? AND r = ?
                """, (self.game_number, q, r))
            else:
                cursor.execute(f"""
                    DELETE FROM {table_name}
                    WHERE game_number = ? AND generation = ? AND q = ? AND r = ?
                """, (self.game_number, generation, q, r))

            conn.commit()
            conn.close()

        def zoom(event):
            factor = 1.1 if event.delta > 0 else 0.9
            canvas.scale("all", event.x, event.y, factor, factor)
            canvas.configure(scrollregion=canvas.bbox("all"))

        canvas.bind("<Button-1>", handle_click)
        canvas.bind("<Button-3>", erase_tile)
        canvas.bind("<MouseWheel>", zoom)

        tk.Label(left_panel, text="Tiles", font=("Arial", 10, "bold")).pack(pady=5)

        for tile in TILE_COLORS:
            tk.Button(
                left_panel,
                text=tile,
                bg=TILE_COLORS[tile],
                width=18,
                command=lambda t=tile: (current_tile.set(t), update_status())
            ).pack(pady=2)

        tk.Label(left_panel, text="Players", font=("Arial", 10, "bold")).pack(pady=10)

        for player in players:
            row = tk.Frame(left_panel)
            row.pack(pady=2)

            dot = tk.Canvas(row, width=16, height=16, bg=left_panel.cget("bg"), highlightthickness=0)
            dot_color = PLAYER_COLOR_MAP.get(player_colors.get(player, ""), player_colors.get(player, "white"))
            dot.create_oval(2, 2, 14, 14, fill=dot_color)
            dot.pack(side="left")

            tk.Button(
                row,
                text=player,
                width=12,
                command=lambda p=player: (current_player.set(p), update_status())
            ).pack(side="left")

        tk.Label(left_panel, text="Special Tile", font=("Arial", 10, "bold")).pack(pady=8)

        special_menu = ttk.Combobox(
            left_panel,
            textvariable=current_special,
            values=SPECIAL_TILES,
            width=18,
            state="readonly"
        )
        special_menu.pack()
        special_menu.bind("<<ComboboxSelected>>", lambda e: current_special.set(special_menu.get()))

        status_label = tk.Label(tab_board, textvariable=status_var, anchor="w", font=("Arial", 9))
        status_label.pack(fill="x", padx=5, pady=2)

        draw_board()
        load_tiles()

        return tab_board

    def load_previous_generation_defaults(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        prev_gen = self.current_gen_index  # because current = index+1

        if prev_gen == 0:
            conn.close()
            return

        # -------------------------
        # Global params
        # -------------------------
        cursor.execute("""
            SELECT temp, oxygen, oceans, venus,
                temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed
            FROM generations
            WHERE game_id = ? AND gen_number = ?
        """, (self.current_game_id, prev_gen))

        row = cursor.fetchone()

        if row:
            t, o, oc, v, tm, om, ocm, vm = row

            def apply(var, max_var, entry, locked, style_func, value, is_maxed):
                if var:
                    var.set(value)

                if is_maxed:
                    max_var.set(True)
                    style_func()  # apply visual style
                    locked["value"] = True

            apply(self.temp_var, self.temp_max, self.temp_entry, self.temp_locked, self.temp_style, t, tm)
            apply(self.oxygen_var, self.oxygen_max, self.oxygen_entry, self.oxygen_locked, self.oxygen_style, o, om)
            apply(self.oceans_var, self.oceans_max, self.oceans_entry, self.oceans_locked, self.oceans_style, oc, ocm)

            if self.venus_var:
                apply(self.venus_var, self.venus_max, self.venus_entry, self.venus_locked, self.venus_style, v, vm)

        # -------------------------
        # Player values
        # -------------------------
        cursor.execute("""
            SELECT name, tr, trade_fleets, colonies
            FROM players_generations
            WHERE game_id = ? AND gen_num = ?
        """, (self.current_game_id, prev_gen))

        for name, tr, fleets, colonies in cursor.fetchall():
            if name in self.tr_vars:
                self.tr_vars[name].set(tr)

            if name in self.fleet_vars:
                self.fleet_vars[name].set(fleets)

            if hasattr(self, "colony_count_vars") and colonies:
                for part in colonies.split(","):
                    cname, val = part.split(":")
                    if cname in self.colony_count_vars:
                        self.colony_count_vars[cname][name].set(int(val))

        # --- Turmoil auto-populate ---
        if "Turmoil" in self.selected_expansions and hasattr(self, "turmoil_coming_var"):
            cursor.execute("""
                SELECT distant_event, coming_event, dominant_party, party_leaders
                FROM generations WHERE game_id = ? AND gen_number = ?
            """, (self.current_game_id, prev_gen))
            trow = cursor.fetchone()
            if trow:
                prev_distant, prev_coming, prev_dominant, prev_leaders_str = trow
                # Coming Event = current_event linked to prev distant event
                if prev_distant:
                    linked = self.get_current_event_for_distant(prev_distant)
                    if linked:
                        self.turmoil_coming_var.set(linked)
                # Current Event = prev gen's coming event
                if prev_coming:
                    self.turmoil_current_var.set(prev_coming)
                # Ruling Party = prev gen's dominant party
                if prev_dominant:
                    self.turmoil_ruling_var.set(prev_dominant)
                # Chairman = party leader of prev gen's dominant party
                if prev_dominant and prev_leaders_str:
                    for part in prev_leaders_str.split(","):
                        if ":" in part:
                            party, leader = part.split(":", 1)
                            if party == prev_dominant and leader and leader != "None":
                                self.turmoil_chairman_var.set(leader)
                                break
                # Distant Event is NOT auto-filled

        conn.close()

    def get_game_number(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT game_number FROM games WHERE game_id = ?",
            (self.current_game_id,)
        )

        result = cursor.fetchone()
        conn.close()

        return result[0] if result else None
    
    def save_current_generation(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        gen = self.current_gen_index + 1

        # --- Global params ---
        def val(v): return v.get() if v else None
        def maxed(m): return 1 if (m and m.get()) else 0

        game_number = self.get_game_number()

        # UPDATE
        cursor.execute("""
            UPDATE generations SET
                game_number = ?,
                temp = ?,
                oxygen = ?,
                oceans = ?,
                venus = ?,
                temp_maxxed = ?,
                oxygen_maxxed = ?,
                oceans_maxxed = ?,
                venus_maxxed = ?,
                end_time = ?
            WHERE game_id = ? AND gen_number = ?
        """, (
            game_number,
            val(self.temp_var),
            val(self.oxygen_var),
            val(self.oceans_var),
            val(self.venus_var),
            maxed(self.temp_max),
            maxed(self.oxygen_max),
            maxed(self.oceans_max),
            maxed(self.venus_max),
            self.end_time_var.get(),
            self.current_game_id,
            gen
        ))

        # INSERT
        if cursor.rowcount == 0:
            cursor.execute("""
                INSERT INTO generations (
                    game_id, game_number, gen_number,
                    temp, oxygen, oceans, venus,
                    temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed,
                    end_time
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.current_game_id, game_number, gen,
                val(self.temp_var),
                val(self.oxygen_var),
                val(self.oceans_var),
                val(self.venus_var),
                maxed(self.temp_max),
                maxed(self.oxygen_max),
                maxed(self.oceans_max),
                maxed(self.venus_max),
                self.end_time_var.get()
            ))
        # --- Player data ---
        for player in self.tr_vars:
            tr = self.tr_vars[player].get()
            fleets = self.fleet_vars.get(player).get() if player in self.fleet_vars else 0

            cursor.execute("""
                INSERT INTO players_generations (game_id, gen_num, name, tr, trade_fleets)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(game_id, gen_num, name)
                DO UPDATE SET
                    tr=excluded.tr,
                    trade_fleets=excluded.trade_fleets
            """, (self.current_game_id, gen, player, tr, fleets))

        # --- Colonies ---
        if hasattr(self, "colony_count_vars"):
            for player in self.tr_vars:
                parts = []
                for colony in self.colony_count_vars:
                    val = self.colony_count_vars[colony][player].get()
                    parts.append(f"{colony}:{val}")

                cursor.execute("""
                    UPDATE players_generations
                    SET colonies = ?
                    WHERE game_id = ? AND gen_num = ? AND name = ?
                """, (",".join(parts), self.current_game_id, gen, player))

        # --- Colony visits ---
        if hasattr(self, "colony_visit_vars"):
            player_visits = defaultdict(list)
            for colony, var in self.colony_visit_vars.items():
                player = var.get()
                if player:
                    player_visits[player].append(colony)

            # Per-player in players_generations
            for player in self.tr_vars:
                cursor.execute("""
                    UPDATE players_generations
                    SET colonies_visited = ?
                    WHERE game_id = ? AND gen_num = ? AND name = ?
                """, (",".join(player_visits.get(player, [])), self.current_game_id, gen, player))

            # All visited colonies in generations.colonies_visited
            all_visited = [c for c, var in self.colony_visit_vars.items() if var.get()]
            cursor.execute("""
                UPDATE generations SET colonies_visited = ?
                WHERE game_id = ? AND gen_number = ?
            """, (",".join(all_visited), self.current_game_id, gen))

        # --- Turmoil ---
        if "Turmoil" in self.selected_expansions and hasattr(self, "turmoil_distant_var"):
            leaders_str = ",".join(
                f"{p}:{self.turmoil_leader_vars[p].get()}"
                for p in PARTIES if p in self.turmoil_leader_vars
            )
            neutral_str = ",".join(
                f"{p}:{self.turmoil_neutral_vars[p].get()}"
                for p in PARTIES if p in self.turmoil_neutral_vars
            )
            cursor.execute("""
                UPDATE generations SET
                    ruling_party = ?, chairman = ?, dominant_party = ?,
                    distant_event = ?, coming_event = ?, current_event = ?,
                    party_leaders = ?, neutral_delegates = ?
                WHERE game_id = ? AND gen_number = ?
            """, (
                self.turmoil_ruling_var.get(),
                self.turmoil_chairman_var.get(),
                self.turmoil_dominant_var.get(),
                self.turmoil_distant_var.get(),
                self.turmoil_coming_var.get(),
                self.turmoil_current_var.get(),
                leaders_str, neutral_str,
                self.current_game_id, gen
            ))

            for player in self.tr_vars:
                if player in self.turmoil_delegate_vars:
                    delegates_str = ",".join(
                        f"{p}:{self.turmoil_delegate_vars[player][p].get()}"
                        for p in PARTIES if p in self.turmoil_delegate_vars[player]
                    )
                    cursor.execute("""
                        UPDATE players_generations SET delegates = ?
                        WHERE game_id = ? AND gen_num = ? AND name = ?
                    """, (delegates_str, self.current_game_id, gen, player))

        gen = self.current_gen_index + 1

        # -------------------------
        # DELETE current generation cards
        # -------------------------
        cursor.execute("""
            DELETE FROM players_cards
            WHERE game_number = ? AND generation = ?
        """, (self.game_number, gen))

        # -------------------------
        # REINSERT from memory
        # -------------------------
        for player in self.cards_played:
            for ctype in self.cards_played[player]:
                for card in self.cards_played[player][ctype]:
                    cursor.execute("""
                        INSERT INTO players_cards (game_number, player, card, generation, type)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        self.game_number,
                        player,
                        card,
                        gen,
                        ctype   # "Automated", "Action/Effect", "Event", or "Prelude"
                    ))

        # -------------------------
        # RECOMPUTE totals
        # -------------------------
        for player in self.cards_played:

            cursor.execute("""
                SELECT c.type
                FROM players_cards pc
                JOIN cards c ON pc.card = c.name
                WHERE pc.game_number = ?
                AND pc.player = ?
                AND pc.generation <= ?
            """, (
                self.game_number,
                player,
                gen
            ))

            green = blue = red = 0

            for (ctype,) in cursor.fetchall():
                ctype = ctype.lower()
                if ctype == "automated":
                    green += 1
                elif ctype == "action/effect":
                    blue += 1
                elif ctype == "event":
                    red += 1

            cursor.execute("""
                UPDATE players_generations
                SET green_cards = ?, blue_cards = ?, red_cards = ?
                WHERE game_id = ? AND gen_num = ? AND name = ?
            """, (
                green, blue, red,
                self.current_game_id, gen, player
            ))

        conn.commit()
        conn.close()

    def load_cards_for_generation(self):
        gen = self.current_gen_index + 1

        # Reset
        players = self.get_players_in_game()
        self.cards_played = {
            p: {"Automated": [], "Action/Effect": [], "Event": [], "Prelude": []}
            for p in players
        }

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT player, card, type
            FROM players_cards
            WHERE game_number = ? AND generation = ?
        """, (self.game_number, gen))

        for player, card, stored_type in cursor.fetchall():
            if stored_type == "Prelude":
                if player in self.cards_played:
                    self.cards_played[player]["Prelude"].append(card)
                continue

            cursor.execute("SELECT type FROM cards WHERE name = ?", (card,))
            result = cursor.fetchone()
            if not result:
                continue
            ctype = result[0]
            if ctype.lower() == "automated":
                self.cards_played[player]["Automated"].append(card)
            elif ctype.lower() == "action/effect":
                self.cards_played[player]["Action/Effect"].append(card)
            elif ctype.lower() == "event":
                self.cards_played[player]["Event"].append(card)

        conn.close()

    def load_cards_by_type(self, expansions):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Normalize expansions
        normalized = [e.strip().lower() for e in expansions]

        conditions = []
        params = []

        # ✅ ALWAYS include Base + Corp Era + Promo
        conditions.append("(LOWER(expansion) LIKE ? OR LOWER(expansion) LIKE ? OR LOWER(expansion) LIKE ?)")
        params.extend(["%base%", "%corp mode%", "%promo%"])

        # Add selected expansions
        for exp in normalized:
            conditions.append("LOWER(expansion) LIKE ?")
            params.append(f"%{exp}%")

        query = f"""
            SELECT name, type, expansion
            FROM cards
            WHERE {" OR ".join(conditions)}
        """

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        print("Game expansions:", expansions)
        print("Cards loaded:", len(rows))

        self.cards_by_type = {
            "Automated": [],
            "Action/Effect": [],
            "Event": []
        }

        for name, ctype, expansion in rows:
            if ctype.lower() == "automated":
                self.cards_by_type["Automated"].append(name)
            elif ctype.lower() == "action/effect":
                self.cards_by_type["Action/Effect"].append(name)
            elif ctype.lower() == "event":
                self.cards_by_type["Event"].append(name)

    def render_endgame_entry(self):
        self.clear_content()
        self.gen_label.config(text="Endgame")

        frame = tk.Frame(self.scroll_frame)
        frame.pack(fill="both", expand=True)

        notebook = ttk.Notebook(frame)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        players = self.get_players_in_game()
        milestone_counts = self.get_milestone_counts()
        award_counts = self.get_award_counts()

        # === Tab 1: Final Points ===
        tab_fp = tk.Frame(notebook); notebook.add(tab_fp, text="Final Points")
        end_time_var = tk.StringVar(value="")
        winner_var = tk.StringVar(value=players[0] if players else "")
        tr_vars = {}
        card_pts_vars = {}
        green_pts_vars = {}
        city_pts_vars = {}
        final_pts_vars = {}

        def recompute_final(player):
            tr = int(tr_vars[player].get() or 0)
            c = int(card_pts_vars[player].get() or 0)
            g = int(green_pts_vars[player].get() or 0)
            ci = int(city_pts_vars[player].get() or 0)
            m = milestone_counts.get(player, 0) * 5
            f = sum(1 for aw in award_vars if player in award_vars[aw]["first_selected"]) * 5
            s = sum(1 for aw in award_vars if player in award_vars[aw]["second_selected"]) * 2
            total = tr + c + g + ci + m + f + s
            final_pts_vars[player].set(total)

        def bind_recompute(player, var):
            var.trace_add("write", lambda *args: recompute_final(player))

        tk.Label(tab_fp, text="End Time (HH:MM):").grid(row=0, column=0, sticky="w", pady=2)
        tk.Entry(tab_fp, textvariable=end_time_var, width=10).grid(row=0, column=1, sticky="w", pady=2)
        tk.Label(tab_fp, text="Winner").grid(row=1, column=0, sticky="w", pady=2)
        ttk.Combobox(tab_fp, textvariable=winner_var, values=players, state="readonly").grid(row=1, column=1, sticky="w", pady=2)

        headers = ["Player", "TR", "Card", "Greenery", "Cities", "Final"]
        for c, h in enumerate(headers):
            tk.Label(tab_fp, text=h, font=("Arial", 10, "bold")).grid(row=2, column=c, padx=5, pady=4)

        # load existing final generation values from players_generations
        cur_gen = self.total_generations
        conn = sqlite3.connect(DB_NAME); cursor = conn.cursor()
        lod = {}
        cursor.execute("SELECT name, tr FROM players_generations WHERE game_id = ? AND gen_num = ?", (self.current_game_id, cur_gen))
        for name, tr in cursor.fetchall(): lod[name] = tr
        conn.close()

        eg_player_color_names = self.get_player_colors_in_game()
        for i, player in enumerate(players, start=3):
            pfg = PLAYER_LABEL_COLORS.get(eg_player_color_names.get(player, ""), "#000000")
            tk.Label(tab_fp, text=player, fg=pfg).grid(row=i, column=0, padx=5, pady=2)
            tr_vars[player] = tk.StringVar(value=str(lod.get(player, 0)))
            card_pts_vars[player] = tk.StringVar(value="0")
            green_pts_vars[player] = tk.StringVar(value="0")
            city_pts_vars[player] = tk.StringVar(value="0")
            final_pts_vars[player] = tk.StringVar(value="0")

            e1 = tk.Entry(tab_fp, textvariable=tr_vars[player], width=6); e1.grid(row=i, column=1, padx=3)
            e2 = tk.Entry(tab_fp, textvariable=card_pts_vars[player], width=6); e2.grid(row=i, column=2, padx=3)
            e3 = tk.Entry(tab_fp, textvariable=green_pts_vars[player], width=6); e3.grid(row=i, column=3, padx=3)
            e4 = tk.Entry(tab_fp, textvariable=city_pts_vars[player], width=6); e4.grid(row=i, column=4, padx=3)
            tk.Entry(tab_fp, textvariable=final_pts_vars[player], width=8, state="readonly").grid(row=i, column=5, padx=3)

            for v in (tr_vars[player], card_pts_vars[player], green_pts_vars[player], city_pts_vars[player]):
                v.trace_add("write", lambda *args, p=player: recompute_final(p))

        # === Tab 2: Awards ===
        tab_aw = tk.Frame(notebook); notebook.add(tab_aw, text="Awards")
        award_options = self.get_map_awards()
        award_vars = {}
        
        for r, award in enumerate(award_options):
            tk.Label(tab_aw, text=award, font=("Arial", 10, "bold")).grid(row=r, column=0, sticky="w", pady=5, padx=5)
            award_vars[award] = {"first_selected": set(), "second_selected": set()}
            
            for c, player in enumerate(players):
                fv = tk.IntVar()
                sv = tk.IntVar()

                def on_first_check(a=award, p=player, v=fv):
                    if v.get():
                        award_vars[a]["first_selected"].add(p)
                    else:
                        award_vars[a]["first_selected"].discard(p)

                def on_second_check(a=award, p=player, v=sv):
                    if v.get():
                        award_vars[a]["second_selected"].add(p)
                    else:
                        award_vars[a]["second_selected"].discard(p)

                tk.Checkbutton(tab_aw, text=f"{player} 1st", variable=fv, command=on_first_check).grid(row=r, column=c*2+1, sticky="w", padx=2)
                tk.Checkbutton(tab_aw, text=f"{player} 2nd", variable=sv, command=on_second_check).grid(row=r, column=c*2+2, sticky="w", padx=2)

        # === Tab 3: Production ===
        tab_prod = tk.Frame(notebook); notebook.add(tab_prod, text="Production")
        resources = ["megacredits", "steel", "titanium", "plants", "energy", "heat"]
        prod_vars = {player:{r:tk.IntVar(value=0) for r in resources} for player in players }
        for c, r in enumerate(["Player"] + resources):
            tk.Label(tab_prod, text=r, font=("Arial", 10, "bold")).grid(row=0, column=c, padx=5, pady=4)
        for i, player in enumerate(players, start=1):
            pfg = PLAYER_LABEL_COLORS.get(eg_player_color_names.get(player, ""), "#000000")
            tk.Label(tab_prod, text=player, fg=pfg).grid(row=i, column=0, padx=5, pady=2, sticky="w")
            for c, r in enumerate(resources, start=1):
                tk.Entry(tab_prod, textvariable=prod_vars[player][r], width=6).grid(row=i, column=c, padx=3)

        # === Tab 4: Board ===
        tab_board = tk.Frame(notebook)
        notebook.add(tab_board, text="Board")

        gen_endgame = self.total_generations
        map_id_endgame = self.get_map_id()
        radius_endgame = 5 if map_id_endgame == 2 else 4

        board_frame_eg = tk.Frame(tab_board)
        board_frame_eg.pack(fill="both", expand=True)

        left_panel_eg = tk.Frame(board_frame_eg, width=200)
        left_panel_eg.pack(side="left", fill="y", padx=5)

        canvas_eg = tk.Canvas(board_frame_eg, bg="#1e1e1e")
        canvas_eg.pack(side="right", fill="both", expand=True)

        hex_lookup_eg = {}
        owner_dots_eg = {}
        hex_size_eg = 10
        current_tile_eg = tk.StringVar(value="")
        current_player_eg = tk.StringVar(value="")
        current_special_eg = tk.StringVar(value="")
        player_colors_eg = {}

        for player in players:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM players_games WHERE game_id = ? AND name = ?",
                          (self.current_game_id, player))
            row = cursor.fetchone()
            if row:
                color_value = row[0] or "White"
                player_colors_eg[player] = PLAYER_COLOR_MAP.get(color_value, color_value)
            conn.close()

        status_var_eg = tk.StringVar(value="Tile=None | Player=None")
        
        def update_status_eg():
            tile = current_tile_eg.get() or "None"
            player = current_player_eg.get() or "None"
            status_var_eg.set(f"Tile={tile} | Player={player}")

        def hex_center_eg(item):
            coords = canvas_eg.coords(item)
            xs = coords[0::2]
            ys = coords[1::2]
            return sum(xs)/6, sum(ys)/6

        def get_tile_item_eg(x, y):
            overlapping = canvas_eg.find_overlapping(x, y, x, y)
            for item in overlapping:
                if item in hex_lookup_eg:
                    return item
            nearest = canvas_eg.find_closest(x, y)
            if nearest and nearest[0] in hex_lookup_eg:
                return nearest[0]
            return None

        def draw_board_eg():
            nonlocal hex_size_eg
            canvas_eg.delete("all")
            hex_lookup_eg.clear()
            owner_dots_eg.clear()

            canvas_eg.update_idletasks()
            w = canvas_eg.winfo_width()
            h = canvas_eg.winfo_height()

            if w <= 1 or h <= 1:
                return

            effective_w = w * 0.9
            effective_h = h * 0.9
            hex_size_eg = min(effective_w / ((2*radius_endgame + 1) * math.sqrt(3)), effective_h / ((2*radius_endgame + 1) * 1.5))
            if hex_size_eg <= 0:
                hex_size_eg = 10

            cx, cy = w / 2, h / 2

            for q in range(-radius_endgame, radius_endgame+1):
                r1 = max(-radius_endgame, -q-radius_endgame)
                r2 = min(radius_endgame, -q+radius_endgame)

                for rr in range(r1, r2+1):
                    x = hex_size_eg * math.sqrt(3) * (q + rr/2) + cx
                    y = hex_size_eg * 1.5 * rr + cy

                    pts = []
                    for i in range(6):
                        angle = math.radians(60*i - 30)
                        pts.extend([
                            x + hex_size_eg * math.cos(angle),
                            y + hex_size_eg * math.sin(angle)
                        ])

                    poly = canvas_eg.create_polygon(
                        pts,
                        outline="white",
                        fill="#333",
                        width=2,
                        tags=("tile",)
                    )
                    hex_lookup_eg[poly] = (q, rr)

        def load_tiles_eg():
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT q, r, tile_type, owner
                FROM tiles
                WHERE game_number = ?
            """, (self.game_number,))

            rows = cursor.fetchall()
            conn.close()

            for item, (q, r) in hex_lookup_eg.items():
                for rq, rr, tile, owner in rows:
                    if q == rq and r == rr:
                        dr_eg = hex_size_eg * 0.25
                        if tile not in ("Reserved", "Nomad"):
                            canvas_eg.itemconfig(item, fill=TILE_COLORS.get(tile, "#333"))

                        if tile == "Nomad":
                            x, y = hex_center_eg(item)
                            owner_dots_eg[item] = canvas_eg.create_rectangle(
                                x-dr_eg, y-dr_eg, x+dr_eg, y+dr_eg,
                                fill="#FFD700", outline=""
                            )
                        elif owner and owner in player_colors_eg:
                            x, y = hex_center_eg(item)
                            owner_dots_eg[item] = canvas_eg.create_oval(
                                x-dr_eg, y-dr_eg, x+dr_eg, y+dr_eg,
                                fill=player_colors_eg[owner], outline=""
                            )

        def handle_click_eg(event):
            x = canvas_eg.canvasx(event.x)
            y = canvas_eg.canvasy(event.y)
            item = get_tile_item_eg(x, y)
            if item is None:
                return

            tile = current_tile_eg.get().strip()
            if not tile or tile == "None":
                return

            is_reserved_eg = (tile == "Reserved")
            is_nomad_eg = (tile == "Nomad")
            if not is_reserved_eg and not is_nomad_eg and tile not in TILE_COLORS:
                return

            q, r = hex_lookup_eg[item]
            if not is_reserved_eg and not is_nomad_eg:
                canvas_eg.itemconfig(item, fill=TILE_COLORS[tile])

            if item in owner_dots_eg:
                canvas_eg.delete(owner_dots_eg[item])
                del owner_dots_eg[item]

            dr_eg = hex_size_eg * 0.25
            if is_nomad_eg:
                x, y = hex_center_eg(item)
                owner_dots_eg[item] = canvas_eg.create_rectangle(
                    x-dr_eg, y-dr_eg, x+dr_eg, y+dr_eg,
                    fill="#FFD700", outline=""
                )
            else:
                player = current_player_eg.get().strip()
                if tile != "Ocean" and player and player != "None" and player in player_colors_eg:
                    x, y = hex_center_eg(item)
                    owner_dots_eg[item] = canvas_eg.create_oval(
                        x-dr_eg, y-dr_eg, x+dr_eg, y+dr_eg,
                        fill=player_colors_eg[player], outline=""
                    )

            player = current_player_eg.get().strip()
            owner_to_save_eg = None if is_nomad_eg else (player if player else None)
            save_tile_eg(q, r, tile, owner_to_save_eg, current_special_eg.get())

        def erase_tile_eg(event):
            x = canvas_eg.canvasx(event.x)
            y = canvas_eg.canvasy(event.y)
            item = get_tile_item_eg(x, y)
            if item is None:
                return

            q, r = hex_lookup_eg[item]
            canvas_eg.itemconfig(item, fill="#333")

            if item in owner_dots_eg:
                canvas_eg.delete(owner_dots_eg[item])
                del owner_dots_eg[item]

            delete_tile_eg(q, r)

        def zoom_eg(event):
            factor = 1.1 if event.delta > 0 else 0.9
            canvas_eg.scale("all", event.x, event.y, factor, factor)
            canvas_eg.configure(scrollregion=canvas_eg.bbox("all"))

        canvas_eg.bind("<Button-1>", handle_click_eg)
        canvas_eg.bind("<Button-3>", erase_tile_eg)
        canvas_eg.bind("<MouseWheel>", zoom_eg)

        def save_tile_eg(q, r, tile_type, owner, special):
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO tiles
                (game_number, q, r, tile_type, special_type, owner)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (self.game_number, q, r, tile_type, special, owner))

            conn.commit()
            conn.close()

        def delete_tile_eg(q, r):
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM tiles
                WHERE game_number = ? AND q = ? AND r = ?
            """, (self.game_number, q, r))

            conn.commit()
            conn.close()

        tk.Label(left_panel_eg, text="Tiles", font=("Arial", 10, "bold")).pack(pady=5)

        for tile in TILE_COLORS:
            tk.Button(
                left_panel_eg,
                text=tile,
                bg=TILE_COLORS[tile],
                width=18,
                command=lambda t=tile: (current_tile_eg.set(t), update_status_eg())
            ).pack(pady=2)

        tk.Button(
            left_panel_eg,
            text="Reserve",
            bg="#555555",
            fg="white",
            width=18,
            command=lambda: (current_tile_eg.set("Reserved"), update_status_eg())
        ).pack(pady=2)

        tk.Button(
            left_panel_eg,
            text="Nomad",
            bg="#997700",
            fg="white",
            width=18,
            command=lambda: (current_tile_eg.set("Nomad"), update_status_eg())
        ).pack(pady=2)

        tk.Label(left_panel_eg, text="Players", font=("Arial", 10, "bold")).pack(pady=10)

        for player in players:
            row = tk.Frame(left_panel_eg)
            row.pack(pady=2)

            dot = tk.Canvas(row, width=16, height=16, bg=left_panel_eg.cget("bg"), highlightthickness=0)
            color_value = player_colors_eg.get(player, "White")
            dot_color = PLAYER_COLOR_MAP.get(color_value, color_value if color_value else "white")
            dot.create_oval(2, 2, 14, 14, fill=dot_color)
            dot.pack(side="left")

            tk.Button(
                row,
                text=player,
                width=12,
                command=lambda p=player: (current_player_eg.set(p), update_status_eg())
            ).pack(side="left")

        tk.Label(left_panel_eg, text="Special Tile", font=("Arial", 10, "bold")).pack(pady=8)

        special_var_eg = tk.StringVar()
        special_menu_eg = ttk.Combobox(
            left_panel_eg,
            textvariable=special_var_eg,
            values=SPECIAL_TILES,
            width=18,
            state="readonly"
        )
        special_menu_eg.pack()
        special_menu_eg.bind("<<ComboboxSelected>>", lambda e: current_special_eg.set(special_var_eg.get()))

        status_label_eg = tk.Label(tab_board, textvariable=status_var_eg, anchor="w", font=("Arial", 9))
        status_label_eg.pack(fill="x", padx=5, pady=2)

        def on_canvas_eg_resize(event):
            draw_board_eg()
            load_tiles_eg()

        canvas_eg.bind("<Configure>", on_canvas_eg_resize)

        def initial_draw_eg():
            draw_board_eg()
            load_tiles_eg()

        self.root.after(100, initial_draw_eg)

        # === Tab 5: Resources ===
        tab_res = tk.Frame(notebook)
        notebook.add(tab_res, text="Resources")

        # Scrollable container for the resources tab
        res_canvas = tk.Canvas(tab_res)
        res_vsb = ttk.Scrollbar(tab_res, orient="vertical", command=res_canvas.yview)
        res_inner = tk.Frame(res_canvas)
        res_inner.bind("<Configure>", lambda e: res_canvas.configure(scrollregion=res_canvas.bbox("all")))
        res_canvas.create_window((0, 0), window=res_inner, anchor="nw")
        res_canvas.configure(yscrollcommand=res_vsb.set)
        res_canvas.pack(side="left", fill="both", expand=True)
        res_vsb.pack(side="right", fill="y")
        res_canvas.bind("<MouseWheel>", lambda e: res_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        # {player: {"corp": IntVar or None,
        #           "preludes": [(label, IntVar), ...],
        #           "cards":    [(card_name, IntVar), ...]}}
        resource_vars = {}

        conn_r = sqlite3.connect(DB_NAME)
        cur_r  = conn_r.cursor()

        for col_idx, player in enumerate(players):
            section = tk.LabelFrame(res_inner, text=player, font=("Arial", 11, "bold"))
            section.grid(row=0, column=col_idx, padx=12, pady=8, sticky="n")

            resource_vars[player] = {"corp": None, "preludes": [], "cards": []}

            row_r = 0

            # --- Corporation ---
            cur_r.execute("""
                SELECT pg.corporation, c.corp_resource
                FROM players_games pg
                JOIN corporations c ON pg.corporation = c.name
                WHERE pg.game_id=? AND pg.name=?
            """, (self.current_game_id, player))
            corp_row = cur_r.fetchone()
            if corp_row and corp_row[1]:
                corp_name, corp_res_type = corp_row
                tk.Label(section, text=f"{corp_name} ({corp_res_type})",
                         font=("Arial", 9, "bold")).grid(row=row_r, column=0, sticky="w", padx=4)
                var = tk.IntVar(value=0)
                tk.Entry(section, textvariable=var, width=6).grid(row=row_r, column=1, padx=4)
                resource_vars[player]["corp"] = (corp_name, var)
                row_r += 1

            # --- Regular preludes (prelude1/2/extra) that hold resources ---
            cur_r.execute("""
                SELECT prelude1, prelude2, prelude3
                FROM players_games WHERE game_id=? AND name=?
            """, (self.current_game_id, player))
            pg_row = cur_r.fetchone()
            if pg_row:
                all_preludes = []
                p1, p2, p3 = pg_row
                if p1: all_preludes.append(("Prelude 1", p1))
                if p2: all_preludes.append(("Prelude 2", p2))
                # prelude3 may be comma-separated list of extras
                if p3:
                    extras = [x.strip() for x in p3.split(",") if x.strip()]
                    for idx, ex in enumerate(extras, start=3):
                        all_preludes.append((f"Prelude {idx}", ex))

                for slot_label, prelude_name in all_preludes:
                    cur_r.execute(
                        "SELECT prelude_resource FROM preludes WHERE name=?", (prelude_name,))
                    pr = cur_r.fetchone()
                    if pr and pr[0]:
                        tk.Label(section,
                                 text=f"{slot_label}: {prelude_name} ({pr[0]})",
                                 font=("Arial", 9)).grid(row=row_r, column=0, sticky="w", padx=4)
                        var = tk.IntVar(value=0)
                        tk.Entry(section, textvariable=var, width=6).grid(row=row_r, column=1, padx=4)
                        resource_vars[player]["preludes"].append((slot_label, prelude_name, var))
                        row_r += 1

            # --- Board of Directors preludes (in players_cards, type='Prelude') ---
            cur_r.execute("""
                SELECT DISTINCT pc.card, p.prelude_resource
                FROM players_cards pc
                JOIN preludes p ON pc.card = p.name
                WHERE pc.game_number=? AND pc.player=? AND pc.type='Prelude'
                  AND p.prelude_resource IS NOT NULL AND p.prelude_resource != ''
            """, (self.game_number, player))
            for bod_card, bod_res in cur_r.fetchall():
                tk.Label(section, text=f"{bod_card} ({bod_res}) [BoD]",
                         font=("Arial", 9)).grid(row=row_r, column=0, sticky="w", padx=4)
                var = tk.IntVar(value=0)
                tk.Entry(section, textvariable=var, width=6).grid(row=row_r, column=1, padx=4)
                resource_vars[player]["preludes"].append((bod_card, bod_card, var))
                row_r += 1

            # --- Cards with resources ---
            cur_r.execute("""
                SELECT DISTINCT pc.card, c.resource
                FROM players_cards pc
                JOIN cards c ON pc.card = c.name
                WHERE pc.game_number=? AND pc.player=?
                  AND c.resource IS NOT NULL AND c.resource != ''
                ORDER BY pc.card
            """, (self.game_number, player))
            for card_name, res_type in cur_r.fetchall():
                tk.Label(section, text=f"{card_name} ({res_type})",
                         font=("Arial", 9)).grid(row=row_r, column=0, sticky="w", padx=4)
                var = tk.IntVar(value=0)
                tk.Entry(section, textvariable=var, width=6).grid(row=row_r, column=1, padx=4)
                resource_vars[player]["cards"].append((card_name, var))
                row_r += 1

            if row_r == 0:
                tk.Label(section, text="No resource cards/preludes/corps",
                         fg="grey", font=("Arial", 9)).grid(row=0, column=0, columnspan=2, padx=4)

        conn_r.close()

        # === Tab 6: Turmoil (endgame) ===
        eg_turmoil_ruling_var    = tk.StringVar()
        eg_turmoil_chairman_var  = tk.StringVar()
        eg_turmoil_dominant_var  = tk.StringVar()
        eg_turmoil_leader_vars   = {}
        eg_turmoil_neutral_vars  = {}
        eg_turmoil_delegate_vars = {}

        if "Turmoil" in self.selected_expansions:
            tab_tur_eg = tk.Frame(notebook)
            notebook.add(tab_tur_eg, text="Turmoil")

            eg_party_options = ["None", "Neutral"] + players
            eg_player_color_names = self.get_player_colors_in_game()

            # ---- Turmoil row ----
            tur_eg_frame = tk.LabelFrame(tab_tur_eg, text="Turmoil")
            tur_eg_frame.pack(fill="x", padx=10, pady=10)

            for col, (label, var, opts) in enumerate([
                ("Ruling Party",   eg_turmoil_ruling_var,   [""] + PARTIES),
                ("Chairman",       eg_turmoil_chairman_var,  [""] + eg_party_options),
                ("Dominant Party", eg_turmoil_dominant_var,  [""] + PARTIES),
            ]):
                tk.Label(tur_eg_frame, text=label).grid(row=0, column=col, padx=10, pady=2)
                ttk.Combobox(tur_eg_frame, textvariable=var, values=opts,
                             width=18, state="readonly").grid(row=1, column=col, padx=10, pady=4)

            # ---- Delegate table ----
            del_eg_frame = tk.Frame(tab_tur_eg)
            del_eg_frame.pack(fill="x", padx=10, pady=5)

            tk.Label(del_eg_frame, text="", width=12).grid(row=0, column=0, sticky="w")
            for ci, party in enumerate(PARTIES):
                tk.Label(del_eg_frame, text=party, font=("Arial", 9, "bold"), width=12).grid(
                    row=0, column=ci + 1, padx=3)

            tk.Label(del_eg_frame, text="Party Leader", width=12, anchor="w").grid(row=1, column=0, sticky="w")
            for ci, party in enumerate(PARTIES):
                var = tk.StringVar(value="None")
                eg_turmoil_leader_vars[party] = var
                ttk.Combobox(del_eg_frame, textvariable=var, values=eg_party_options,
                             width=10, state="readonly").grid(row=1, column=ci + 1, padx=3, pady=2)

            tk.Label(del_eg_frame, text="Neutral", width=12, anchor="w").grid(row=2, column=0, sticky="w")
            for ci, party in enumerate(PARTIES):
                var = tk.IntVar(value=0)
                eg_turmoil_neutral_vars[party] = var
                tk.Entry(del_eg_frame, textvariable=var, width=5).grid(row=2, column=ci + 1, padx=3, pady=2)

            for ri, player in enumerate(players):
                pfg = PLAYER_LABEL_COLORS.get(eg_player_color_names.get(player, ""), "#000000")
                tk.Label(del_eg_frame, text=player, width=12, anchor="w", fg=pfg).grid(
                    row=ri + 3, column=0, sticky="w")
                eg_turmoil_delegate_vars[player] = {}
                for ci, party in enumerate(PARTIES):
                    var = tk.IntVar(value=0)
                    eg_turmoil_delegate_vars[player][party] = var
                    tk.Entry(del_eg_frame, textvariable=var, width=5).grid(
                        row=ri + 3, column=ci + 1, padx=3, pady=2)

            # Auto-populate from final generation
            conn_t = sqlite3.connect(DB_NAME)
            cur_t  = conn_t.cursor()
            cur_t.execute("""
                SELECT ruling_party, chairman, dominant_party,
                       party_leaders, neutral_delegates
                FROM generations WHERE game_id = ? AND gen_number = ?
            """, (self.current_game_id, self.total_generations))
            trow = cur_t.fetchone()
            if trow and any(v for v in trow):
                ruling, chair, dominant, leaders_str, neutral_str = trow
                if ruling:   eg_turmoil_ruling_var.set(ruling)
                if chair:    eg_turmoil_chairman_var.set(chair)
                if dominant: eg_turmoil_dominant_var.set(dominant)
                if leaders_str:
                    for part in leaders_str.split(","):
                        if ":" in part:
                            party, leader = part.split(":", 1)
                            if party in eg_turmoil_leader_vars:
                                eg_turmoil_leader_vars[party].set(leader)
                if neutral_str:
                    for part in neutral_str.split(","):
                        if ":" in part:
                            party, count = part.split(":", 1)
                            if party in eg_turmoil_neutral_vars:
                                try: eg_turmoil_neutral_vars[party].set(int(count))
                                except: pass

            cur_t.execute("""
                SELECT name, delegates FROM players_generations
                WHERE game_id = ? AND gen_num = ?
            """, (self.current_game_id, self.total_generations))
            for name, delegates_str in cur_t.fetchall():
                if delegates_str and name in eg_turmoil_delegate_vars:
                    for part in delegates_str.split(","):
                        if ":" in part:
                            party, count = part.split(":", 1)
                            if party in eg_turmoil_delegate_vars[name]:
                                try: eg_turmoil_delegate_vars[name][party].set(int(count))
                                except: pass
            conn_t.close()

        # Save button
        def save_endgame():
            winner = winner_var.get()
            end_time = end_time_var.get().strip()
            if not end_time:
                tk.messagebox.showerror("Error", "Enter end time.")
                return

            # duration from start/end
            try:
                from datetime import datetime
                fmt = "%H:%M"
                start_dt = datetime.strptime(self.start_time, fmt)
                end_dt = datetime.strptime(end_time, fmt)
                duration = int((end_dt - start_dt).total_seconds() / 60)
                if duration < 0:
                    duration += 24*60
            except Exception as e:
                print(f"Duration calc error: {e}")
                duration = None

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    UPDATE games SET winner = ?, end_time = ?, duration_minutes = ?
                    WHERE game_id = ?
                """, (winner, end_time, duration, self.current_game_id))

                # clear previous final scores
                cursor.execute("DELETE FROM final_scores WHERE game_id = ?", (self.current_game_id,))

                for player in players:
                    milestones = milestone_counts.get(player, 0)
                    first_awards = sum(1 for a in award_vars if player in award_vars[a]["first_selected"])
                    second_awards = sum(1 for a in award_vars if player in award_vars[a]["second_selected"])
                    tr = int(tr_vars[player].get() or 0)
                    cards = int(card_pts_vars[player].get() or 0)
                    greenery = int(green_pts_vars[player].get() or 0)
                    cities = int(city_pts_vars[player].get() or 0)
                    base_final = tr + cards + greenery + cities + milestones*5 + first_awards*5 + second_awards*2
                    final_points = int(final_pts_vars[player].get() or base_final)

                    colony_value = ""
                    if "Colonies" in self.selected_expansions:
                        cursor.execute("""SELECT colonies FROM players_generations
                            WHERE game_id=? AND gen_num=? AND name=?""", (self.current_game_id, self.total_generations, player))
                        row = cursor.fetchone()
                        colony_value = row[0] if row and row[0] else ""

                    cursor.execute("""
                        INSERT INTO final_scores (
                            game_id, player_name, megacredits, steel, titanium, plants, energy, heat,
                            colonies, terraform_rating, awards, second_place_awards,
                            cards_points, greenery_points, cities_points, final_points, is_winner
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        self.current_game_id,
                        player,
                        prod_vars[player]["megacredits"].get(),
                        prod_vars[player]["steel"].get(),
                        prod_vars[player]["titanium"].get(),
                        prod_vars[player]["plants"].get(),
                        prod_vars[player]["energy"].get(),
                        prod_vars[player]["heat"].get(),
                        colony_value,
                        tr,
                        ",".join([a for a in award_vars if player in award_vars[a]["first_selected"]]),
                        ",".join([a for a in award_vars if player in award_vars[a]["second_selected"]]),
                        cards,
                        greenery,
                        cities,
                        final_points,
                        1 if player == winner else 0
                    ))
                
                # --- Resources ---
                for player in players:
                    rvars = resource_vars.get(player, {})

                    # Card resources → players_cards.resources
                    for card_name, var in rvars.get("cards", []):
                        cursor.execute("""
                            UPDATE players_cards SET resources=?
                            WHERE game_number=? AND player=? AND card=?
                        """, (var.get(), self.game_number, player, card_name))

                    # Corp resources → final_scores.corp_resources (integer count)
                    corp_entry = rvars.get("corp")
                    if corp_entry:
                        _, corp_var_res = corp_entry
                        cursor.execute("""
                            UPDATE final_scores SET corp_resources=?
                            WHERE game_id=? AND player_name=?
                        """, (corp_var_res.get(), self.current_game_id, player))

                    # Prelude resources → final_scores.prelude_resources (text)
                    # Also update players_cards.resources for BoD preludes
                    prelude_parts = []
                    for slot_label, prelude_name, var in rvars.get("preludes", []):
                        count = var.get()
                        prelude_parts.append(f"{slot_label}:{count}")
                        # If this came from players_cards (BoD prelude), save resources there too
                        cursor.execute("""
                            UPDATE players_cards SET resources=?
                            WHERE game_number=? AND player=? AND card=? AND type='Prelude'
                        """, (count, self.game_number, player, prelude_name))
                    if prelude_parts:
                        cursor.execute("""
                            UPDATE final_scores SET prelude_resources=?
                            WHERE game_id=? AND player_name=?
                        """, ("; ".join(prelude_parts), self.current_game_id, player))

                # --- Turmoil (endgame) ---
                if "Turmoil" in self.selected_expansions and eg_turmoil_leader_vars:
                    eg_leaders_str = ",".join(
                        f"{p}:{eg_turmoil_leader_vars[p].get()}"
                        for p in PARTIES if p in eg_turmoil_leader_vars
                    )
                    eg_neutral_str = ",".join(
                        f"{p}:{eg_turmoil_neutral_vars[p].get()}"
                        for p in PARTIES if p in eg_turmoil_neutral_vars
                    )
                    chairman_name = eg_turmoil_chairman_var.get()
                    for player in players:
                        cursor.execute("""
                            UPDATE final_scores SET chairman=?, party_leaders=?
                            WHERE game_id=? AND player_name=?
                        """, (
                            1 if player == chairman_name else 0,
                            eg_leaders_str,
                            self.current_game_id, player
                        ))
                    for player in players:
                        if player in eg_turmoil_delegate_vars:
                            del_str = ",".join(
                                f"{p}:{eg_turmoil_delegate_vars[player][p].get()}"
                                for p in PARTIES
                            )
                            cursor.execute("""
                                UPDATE players_generations SET delegates=?
                                WHERE game_id=? AND gen_num=? AND name=?
                            """, (del_str, self.current_game_id, self.total_generations, player))

                conn.commit()
                tk.messagebox.showinfo("Saved", "Endgame results saved.")
            except Exception as e:
                tk.messagebox.showerror("Error", f"Failed to save: {e}")
                print(f"Save error: {e}")
            finally:
                conn.close()
        tk.Button(frame, text="Save Endgame", command=save_endgame).pack(pady=8)

        # allow navigation back
        def back_to_end_generation():
            self.current_gen_index = self.total_generations - 1
            self.render_generation_entry()
            self.load_generation()

        tk.Button(frame, text="< Previous", command=back_to_end_generation).pack(pady=2)

    def get_milestone_counts(self):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT funded_by, COUNT(*)
            FROM funded_milestones
            WHERE game_id = ?
            GROUP BY funded_by
        """, (self.current_game_id,))
        data = {player: count for player, count in c.fetchall()}
        conn.close()
        return data

    def get_award_counts(self):
        conn = sqlite3.connect(DB_NAME); c = conn.cursor()
        c.execute("""
            SELECT funded_by, COUNT(*)
            FROM funded_awards
            WHERE game_id = ?
            GROUP BY funded_by
        """, (self.current_game_id,))
        data = {player: count for player, count in c.fetchall()}
        conn.close()
        return data

if __name__ == "__main__":
    root = tk.Tk()
    app = DataEntryApp(root)
    root.mainloop()