import tkinter as tk
from tkinter import ttk, Label
import sqlite3
from PIL import Image, ImageTk
import os
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure
from datetime import datetime, date
from collections import defaultdict
from datetime import timedelta
from sklearn.linear_model import LinearRegression

DB_NAME = r"C:\Users\rmcot\Documents\Terraforming Mars\terraforming_mars.db"

BASE_DIR = os.path.dirname(__file__)
ASSETS_PATH = os.path.join(BASE_DIR, "assets")

COLOR_MAP = {
    "Red": "#fb9696",
    "Green": "#80e48a",
    "Blue": "#6fcded",
    "Yellow": "#eded8c",
    "Black": "#939393"
}


class GameViewerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Terraforming Mars - Viewer")
        self.root.geometry("1200x600")
        self.root.resizable(False, False)

        # Load background
        self.default_bg = os.path.join(ASSETS_PATH, "tharsis.jpg")
        image = Image.open(self.default_bg)
        image = image.resize((1200, 600), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(image)

        # Background label (parent for content)
        self.bg_label = tk.Label(self.root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, width=1200, height=600)

        # All widgets will now be children of bg_label
        self.content_parent = self.bg_label

        self.main_menu()

    def set_background(self, bg_file):
        """Replace the background image completely."""
        # Destroy the old label
        self.bg_label.destroy()

        # Load new image
        image = Image.open(bg_file)
        image = image.resize((1200, 600), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(image)

        # Create new label
        self.bg_label = tk.Label(self.root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, width=1200, height=600)

        # Reset content_parent so new widgets attach to this label
        self.content_parent = self.bg_label

    def clear_content(self):
        for widget in self.content_parent.winfo_children():
            widget.destroy()

    def hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def rgb_to_hex(rgb):
        return "#{:02x}{:02x}{:02x}".format(*rgb)
    


    
    def build_gradient_table(self, frame, players, row_defs, data):

        import numpy as np
        import matplotlib.colors as mcolors

        # -------------------------------------------------------
        # HEADER ROW
        # -------------------------------------------------------

        tk.Label(
            frame,
            text="",
            font=("Arial", 11, "bold"),
            borderwidth=1,
            relief="solid",
            width=14
        ).grid(row=0, column=0, sticky="nsew")

        for col, player in enumerate(players, start=1):

            tk.Label(
                frame,
                text=player,
                font=("Arial", 11, "bold"),
                borderwidth=1,
                relief="solid",
                width=12,
                anchor="center"
            ).grid(row=0, column=col, sticky="nsew")

        # -------------------------------------------------------
        # TABLE ROWS
        # -------------------------------------------------------

        for r, (row_name, index, cmin, cmax) in enumerate(row_defs, start=1):

            # Row label
            tk.Label(
                frame,
                text=row_name,
                font=("Arial", 11, "bold"),
                bg="#f4f4f4",
                borderwidth=1,
                relief="solid",
                width=14,
                anchor="center"
            ).grid(row=r, column=0, sticky="nsew")

            # Extract values
            vals = [row[index] for row in data]

            # Remove blanks for scaling
            vals_clean = [v for v in vals if v not in (None, "", " ")]

            if vals_clean:
                vmin = min(vals_clean)
                vmax = max(vals_clean)
            else:
                vmin = vmax = 0

            # Convert colors to RGB arrays
            c1 = np.array(mcolors.to_rgb(cmin))
            c2 = np.array(mcolors.to_rgb(cmax))

            # -------------------------------------------------------
            # VALUE CELLS
            # -------------------------------------------------------

            for c, val in enumerate(vals, start=1):

                if val in (None, "", " "):
                    color = "#eeeeee"
                    text_color = "black"
                    display_val = ""
                else:

                    if vmax == vmin:
                        t = 0.5
                    else:
                        t = (val - vmin) / (vmax - vmin)

                    rgb = (1 - t) * c1 + t * c2
                    color = mcolors.to_hex(rgb)

                    # Automatic text contrast
                    brightness = np.mean(rgb)
                    text_color = "white" if brightness < 0.45 else "black"

                    display_val = val

                tk.Label(
                    frame,
                    text=display_val,
                    bg=color,
                    fg=text_color,
                    font=("Arial", 11),
                    borderwidth=1,
                    relief="solid",
                    width=12,
                    anchor="center"
                ).grid(row=r, column=c, sticky="nsew")

        # -------------------------------------------------------
        # GRID EXPANSION
        # -------------------------------------------------------

        for col in range(len(players) + 1):
            frame.grid_columnconfigure(col, weight=1)

        for row in range(len(row_defs) + 1):
            frame.grid_rowconfigure(row, weight=1)


    def interpolate_color(self, val, vmin, vmax, cmin, cmax):

        import matplotlib.colors as mcolors
        import numpy as np

        if vmax == vmin:
            t = 0.5
        else:
            t = (val - vmin) / (vmax - vmin)

        c1 = np.array(mcolors.to_rgb(cmin))
        c2 = np.array(mcolors.to_rgb(cmax))

        c = (1 - t) * c1 + t * c2

        return mcolors.to_hex(c)

    def main_menu(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Game Data Viewer",
            font=("Arial", 18),
            bg="black",
            fg="white"
        ).pack(pady=40)

        tk.Button(
            self.content_parent,
            text="View Games",
            width=20,
            height=2,
            command=self.view_games
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="View Stats",
            width=20,
            height=2,
            command=self.view_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="View Records",
            width=20,
            height=2,
            command=self.view_records
        ).pack(pady=10)


#bug
    def view_games(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Games",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        frame = tk.Frame(self.content_parent)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("Number", "Date", "Winner", "Map", "Type", "Player Count", "Records")

        style = ttk.Style()
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

        tree = ttk.Treeview(frame, columns=columns, show="headings")

        for col in columns:
            tree.heading(col, text=col)

        tree.column("Number", anchor="center", width=70, stretch=False)
        tree.column("Date", anchor="center", width=110)
        tree.column("Winner", anchor="center", width=130)
        tree.column("Map", anchor="center", width=130)
        tree.column("Type", anchor="center", width=130)
        tree.column("Player Count", anchor="center", width=100)
        tree.column("Records", anchor="center", width=70, stretch=False)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)

        def _scroll_tree(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"

        tree.bind("<MouseWheel>", _scroll_tree)

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                g.game_number,
                g.date,
                g.winner,
                m.name,
                g.game_type,
                g.num_players
            FROM games g
            JOIN maps m ON g.map_id = m.map_id
            WHERE g.game_id != 1
            ORDER BY g.game_number
        """)

        rows = cursor.fetchall()
        conn.close()

        game_numbers = [r[0] for r in rows]
        rec_counts = self._count_records_for_games(game_numbers)

        for row in rows:
            game_number = row[0]
            count = rec_counts.get(game_number, 0)
            tree.insert("", tk.END, values=(*row, str(count) if count else "–"))

        tree.bind("<Double-1>", lambda event: self.open_selected_game(tree))

        tk.Button(
            self.content_parent,
            text="Back",
            command=self.main_menu
        ).pack(pady=10)

    def view_stats(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self.content_parent,
            text="View Winners",
            width=20,
            height=2,
            command=self.view_winners
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Categorical Stats",
            width=20,
            height=2,
            command=self.categorical_stats
        ).pack(pady=10)


        tk.Button(
            self.content_parent,
            text="Graphical Stats",
            width=20,
            height=2,
            command=self.graphical_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Map Stats",
            width=20,
            height=2,
            command=self.map_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Timing Stats",
            width=20,
            height=2,
            command=self.timing_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Turmoil Stats",
            width=20,
            height=2,
            command=self.turmoil_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.main_menu
        ).pack(pady=10)

    def categorical_stats(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Categorical Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Player Stats",
            width=20,
            height=2,
            command=self.view_player_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Corp Stats",
            width=20,
            height=2,
            command=self.view_corp_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Prelude Stats",
            width=20,
            height=2,
            command=self.view_prelude_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Colony Stats",
            width=20,
            height=2,
            command=self.view_colony_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Card Stats",
            width=20,
            height=2,
            command=self.card_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Milestones & Awards",
            width=20,
            height=2,
            command=self.milestone_award_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.view_stats #bug
        ).pack(pady=10)

    def map_stats(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Map Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Tile Heatmap",
            width=20,
            height=2,
            command=self.view_tile_heatmap
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Generations Heatmap",
            width=20,
            height=2,
            command=self.view_tile_timing_heatmap
        ).pack(pady=10)


        tk.Button(
            self.content_parent,
            text="Milestone & Award Analytics",
            width=20,
            height=2,
            command=self.view_milestone_award_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.view_stats #bug
        ).pack(pady=10)

    def graphical_stats(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Graphical Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Global Parameter Stats",
            width=20,
            height=2,
            command=self.view_average_global_parameters
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Final Metrics Plots",
            width=20,
            height=2,
            command=self.view_factor_result_scatter
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Correlations",
            width=20,
            height=2,
            command=self.view_correlations
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.view_stats
        ).pack(pady=10)

    def timing_stats(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Timing Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Slowest Players",
            width=20,
            height=2,
            command=self.view_slowest_players
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Date Histogram",
            width=20,
            height=2,
            command=self.view_date_histogram
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Time Histogram",
            width=20,
            height=2,
            command=self.view_time_histogram
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.view_stats
        ).pack(pady=10)

    @staticmethod
    def _parse_time_flexible(t):
        """Parse a time string in ISO format ('2025-05-20 14:30:00') or HH:MM[:SS]."""
        if not t:
            return None
        from datetime import datetime
        try:
            return datetime.fromisoformat(t)
        except Exception:
            pass
        try:
            parts = t.strip().split(":")
            if 2 <= len(parts) <= 3:
                h, m = int(parts[0]), int(parts[1])
                s = int(float(parts[2])) if len(parts) == 3 else 0
                return datetime(2000, 1, 1, h, m, s)
        except Exception:
            pass
        return None

    # ------------------------------------------------------------------
    # Turmoil Stats
    # ------------------------------------------------------------------

    def turmoil_stats(self):
        self.clear_content()
        tk.Label(self.content_parent, text="Turmoil Stats",
                 font=("Arial", 16), bg="black", fg="white").pack(pady=20)
        tk.Button(self.content_parent, text="Party Stats", width=20, height=2,
                  command=self.view_party_stats).pack(pady=10)
        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.view_stats).pack(pady=10)

    def view_party_stats(self):
        import sqlite3, os
        from collections import defaultdict
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Times each party was the ruling party (count gens)
        cursor.execute("""
            SELECT ruling_party, COUNT(*) FROM generations
            WHERE ruling_party IS NOT NULL AND ruling_party != ''
            GROUP BY ruling_party
        """)
        times_in_power = dict(cursor.fetchall())

        # Average total delegates per party across all gens
        cursor.execute("""
            SELECT delegates FROM players_generations
            WHERE delegates IS NOT NULL AND delegates != ''
        """)
        party_delegate_totals = defaultdict(list)   # party -> list of gen totals
        party_gen_counts = defaultdict(int)         # party -> how many gens tracked
        for (dstr,) in cursor.fetchall():
            for part in dstr.split(","):
                if ":" in part:
                    pty, cs = part.split(":", 1)
                    try:
                        party_delegate_totals[pty.strip()].append(int(cs))
                    except:
                        pass

        # Also count neutral delegates from generations.neutral_delegates
        cursor.execute("""
            SELECT neutral_delegates FROM generations
            WHERE neutral_delegates IS NOT NULL AND neutral_delegates != ''
        """)
        for (nstr,) in cursor.fetchall():
            for part in nstr.split(","):
                if ":" in part:
                    pty, cs = part.split(":", 1)
                    try:
                        party_delegate_totals[pty.strip()].append(int(cs))
                    except:
                        pass

        conn.close()

        PARTIES_ORDER = ["Mars First", "Scientists", "Unity", "Greens", "Reds", "Kelvinists"]
        rows = []
        for party in PARTIES_ORDER:
            power = times_in_power.get(party, 0)
            vals = party_delegate_totals.get(party, [])
            avg_del = round(sum(vals) / len(vals), 1) if vals else 0
            rows.append((party, power, avg_del))

        self.clear_content()
        tk.Label(self.content_parent, text="Party Stats",
                 font=("Arial", 16), bg="black", fg="white").pack(pady=10)

        columns = ("Party", "Times in Power", "Avg Delegates per Gen")
        col_widths = {"Party": 160, "Times in Power": 140, "Avg Delegates per Gen": 180}
        tree = self._make_sortable_tree(self.content_parent, columns, col_widths)
        for row in rows:
            tree.insert("", "end", values=row)
        vsb = ttk.Scrollbar(self.content_parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True, padx=20)

        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.turmoil_stats).pack(pady=15)

    # ------------------------------------------------------------------
    # Timing histograms
    # ------------------------------------------------------------------

    def view_date_histogram(self, bin_type="month"):
        import sqlite3, os, calendar
        from collections import Counter
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        from datetime import datetime

        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT date FROM games WHERE date IS NOT NULL AND date != ''")
        raw_dates = [r[0] for r in cursor.fetchall()]
        conn.close()

        parsed = []
        for d in raw_dates:
            for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"):
                try:
                    parsed.append(datetime.strptime(d.strip(), fmt).date())
                    break
                except:
                    pass

        self.clear_content()

        # Toggle buttons
        btn_frame = tk.Frame(self.content_parent, bg="black")
        btn_frame.pack(pady=8)
        tk.Label(btn_frame, text="Bin by:", bg="black", fg="white").pack(side="left", padx=5)
        for lbl, val in [("Month", "month"), ("Week", "week")]:
            relief = "sunken" if bin_type == val else "raised"
            tk.Button(btn_frame, text=lbl, width=8, relief=relief,
                      command=lambda v=val: self.view_date_histogram(v)).pack(side="left", padx=3)

        if not parsed:
            tk.Label(self.content_parent, text="No date data available",
                     font=("Arial", 14), bg="black", fg="white").pack(pady=40)
            tk.Button(self.content_parent, text="Back", width=20, height=2,
                      command=self.timing_stats).pack(pady=10)
            return

        if bin_type == "week":
            counts = Counter((d.isocalendar()[0], d.isocalendar()[1]) for d in parsed)
            sorted_keys = sorted(counts)
            labels = [f"W{w:02d}\n{y}" for y, w in sorted_keys]
            values = [counts[k] for k in sorted_keys]
            xlabel, title = "Week", "Games Played by Week"
        else:
            counts = Counter((d.year, d.month) for d in parsed)
            sorted_keys = sorted(counts)
            labels = [f"{calendar.month_abbr[m]} {y}" for y, m in sorted_keys]
            values = [counts[k] for k in sorted_keys]
            xlabel, title = "Month", "Games Played by Month"

        fig, ax = plt.subplots(figsize=(max(8, len(labels) * 0.55), 5))
        fig.patch.set_facecolor("#1e1e1e"); ax.set_facecolor("#2e2e2e")
        ax.bar(range(len(labels)), values, color="#5599ff")
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha="right", color="white", fontsize=7)
        ax.tick_params(axis="y", colors="white")
        ax.set_xlabel(xlabel, color="white"); ax.set_ylabel("Games Played", color="white")
        ax.set_title(title, color="white")
        for spine in ax.spines.values(): spine.set_edgecolor("#555")
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)
        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.timing_stats).pack(pady=10)
        plt.close(fig)

    def view_time_histogram(self):
        import sqlite3, os
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT start_time, end_time FROM games
            WHERE start_time IS NOT NULL AND start_time != ''
        """)
        game_times = cursor.fetchall()
        conn.close()

        hour_counts = [0] * 24
        any_data = False
        start_minutes = []
        end_minutes = []
        for start_str, end_str in game_times:
            start_dt = self._parse_time_flexible(start_str)
            if not start_dt:
                continue
            any_data = True
            start_minutes.append(start_dt.hour * 60 + start_dt.minute)
            end_dt = self._parse_time_flexible(end_str) if end_str else None

            if end_dt:
                end_minutes.append(end_dt.hour * 60 + end_dt.minute)
                sh, eh = start_dt.hour, end_dt.hour
                if sh <= eh:
                    for h in range(sh, eh + 1):
                        hour_counts[h] += 1
                else:
                    # Overnight: wrap around midnight
                    for h in list(range(sh, 24)) + list(range(0, eh + 1)):
                        hour_counts[h] += 1
            else:
                hour_counts[start_dt.hour] += 1

        avg_start = sum(start_minutes) / len(start_minutes) / 60 if start_minutes else None
        avg_end   = sum(end_minutes)   / len(end_minutes)   / 60 if end_minutes   else None

        self.clear_content()

        if not any_data:
            tk.Label(self.content_parent, text="No time data available",
                     font=("Arial", 14), bg="black", fg="white").pack(pady=40)
            tk.Button(self.content_parent, text="Back", width=20, height=2,
                      command=self.timing_stats).pack(pady=10)
            return

        xs = list(range(24))
        labels = [f"{h:02d}:00" for h in xs]

        fig, ax = plt.subplots(figsize=(12, 5))
        fig.patch.set_facecolor("#1e1e1e"); ax.set_facecolor("#2e2e2e")
        ax.bar(xs, hour_counts, color="#ffaa44", width=0.8)
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, rotation=45, ha="right", color="white", fontsize=8)
        ax.tick_params(axis="y", colors="white")


        ax.set_xlabel("Hour of Day", color="white")
        ax.set_ylabel("Games in Progress", color="white")
        ax.set_title("Active Game Hours", color="white")
        for spine in ax.spines.values(): spine.set_edgecolor("#555")
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.timing_stats).pack(pady=10)
        plt.close(fig)

    def milestone_award_stats(self):
        self.clear_content()
        tk.Label(self.content_parent, text="Milestones & Awards",
                 font=("Arial", 16), bg="black", fg="white").pack(pady=20)
        tk.Button(self.content_parent, text="Milestones", width=20, height=2,
                  command=self.view_milestone_stats).pack(pady=10)
        tk.Button(self.content_parent, text="Awards", width=20, height=2,
                  command=self.view_award_stats).pack(pady=10)
        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.categorical_stats).pack(pady=10)

    def _build_ma_availability(self, cursor, kind):
        """Return {name: game_count} for milestones or awards.
        kind = 'milestones' or 'awards'.
        """
        from collections import defaultdict
        avail = defaultdict(int)
        table  = "milestones" if kind == "milestones" else "awards"
        col    = "available_milestones" if kind == "milestones" else "available_awards"

        # Standard games: derive from the map's milestone/award list
        cursor.execute(f"""
            SELECT t.name, COUNT(DISTINCT g.game_id)
            FROM games g
            JOIN {table} t ON t.map_id = g.map_id
            WHERE g.expansions IS NULL
               OR g.expansions NOT LIKE '%Milestones & Awards%'
            GROUP BY t.name
        """)
        for name, cnt in cursor.fetchall():
            avail[name] += cnt

        # M&A expansion games: derive from the stored available list
        cursor.execute(f"""
            SELECT {col} FROM games
            WHERE expansions LIKE '%Milestones & Awards%'
              AND {col} IS NOT NULL AND {col} != ''
        """)
        for (avail_str,) in cursor.fetchall():
            for name in avail_str.split(","):
                name = name.strip()
                if name:
                    avail[name] += 1

        return avail

    def _make_sortable_tree(self, parent, columns, col_widths):
        """Build a sortable Treeview; returns (tree, sort_by_fn)."""
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        sort_state = {c: False for c in columns}

        def sort_by(col):
            rev = sort_state[col]
            data = []
            for child in tree.get_children(""):
                v = tree.set(child, col)
                if v in ("–", ""):
                    sv = float("-inf") if rev else float("inf")
                else:
                    try:
                        sv = float(v)
                    except:
                        sv = v.lower()
                data.append((sv, child))
            data.sort(reverse=rev)
            for i, (_, child) in enumerate(data):
                tree.move(child, "", i)
            sort_state[col] = not rev

        for col in columns:
            tree.heading(col, text=col, command=lambda c=col: sort_by(c))
            tree.column(col, width=col_widths.get(col, 130), anchor="center")
        return tree

    def view_milestone_stats(self):
        import sqlite3, os
        from collections import defaultdict
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                fm.milestone_name,
                COUNT(*) AS times_funded,
                ROUND(100.0 * SUM(CASE WHEN g.winner = fm.funded_by THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate,
                ROUND(AVG(fm.generation), 1) AS avg_gen
            FROM funded_milestones fm
            LEFT JOIN games g ON fm.game_id = g.game_id
            WHERE fm.funded_by IS NOT NULL AND fm.funded_by != ''
            GROUP BY fm.milestone_name
            ORDER BY times_funded DESC
        """)
        raw = cursor.fetchall()

        avail = self._build_ma_availability(cursor, "milestones")
        conn.close()

        rows = []
        for ms_name, times_funded, win_rate, avg_gen in raw:
            a = avail.get(ms_name, 0)
            fund_rate = round(100.0 * times_funded / a, 1) if a else "–"
            rows.append((ms_name, times_funded, fund_rate, win_rate, avg_gen))

        self.clear_content()
        tk.Label(self.content_parent, text="Milestone Stats",
                 font=("Arial", 16), bg="black", fg="white").pack(pady=10)

        columns   = ("Milestone", "Times Funded", "Fund Rate (%)", "Win Rate (%)", "Avg Gen Funded")
        col_widths = {"Milestone": 220, "Times Funded": 110, "Fund Rate (%)": 110,
                      "Win Rate (%)": 110, "Avg Gen Funded": 130}
        tree = self._make_sortable_tree(self.content_parent, columns, col_widths)

        for row in rows:
            tree.insert("", "end", values=row)

        vsb = ttk.Scrollbar(self.content_parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True, padx=20)

        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.milestone_award_stats).pack(pady=15)

    def view_award_stats(self):
        import sqlite3, os
        from collections import defaultdict
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT fa.award_name, fa.funded_by, fa.game_id, g.winner, fa.generation
            FROM funded_awards fa
            LEFT JOIN games g ON fa.game_id = g.game_id
            WHERE fa.funded_by IS NOT NULL AND fa.funded_by != ''
        """)
        funded_rows = cursor.fetchall()

        cursor.execute("""
            SELECT game_id, player_name, awards
            FROM final_scores WHERE awards IS NOT NULL
        """)
        award_lookup = {}
        for gid, player, awards in cursor.fetchall():
            award_lookup[(gid, player)] = set(
                a.strip() for a in (awards or "").split(",") if a.strip()
            )

        avail = self._build_ma_availability(cursor, "awards")
        conn.close()

        stats = defaultdict(lambda: {"funded": 0, "game_wins": 0, "award_wins": 0, "gen_total": 0.0})
        for award_name, funder, game_id, game_winner, generation in funded_rows:
            s = stats[award_name]
            s["funded"] += 1
            s["gen_total"] += generation or 0
            if game_winner == funder:
                s["game_wins"] += 1
            if award_lookup.get((game_id, funder)) and award_name in award_lookup[(game_id, funder)]:
                s["award_wins"] += 1

        rows = []
        for award_name, s in sorted(stats.items(), key=lambda x: x[1]["funded"], reverse=True):
            n = s["funded"]
            a = avail.get(award_name, 0)
            fund_rate = "–" if award_name == "Hoverlord" else (
                round(100.0 * n / a, 1) if a else "–"
            )
            rows.append((
                award_name,
                n,
                fund_rate,
                round(100.0 * s["game_wins"] / n, 1) if n else 0,
                round(s["gen_total"] / n, 1) if n else 0,
                round(100.0 * s["award_wins"] / n, 1) if n else 0,
            ))

        self.clear_content()
        tk.Label(self.content_parent, text="Award Stats",
                 font=("Arial", 16), bg="black", fg="white").pack(pady=10)

        columns = ("Award", "Times Funded", "Fund Rate (%)", "Game Win Rate (%)",
                   "Avg Gen Funded", "Award Win Rate (%)")
        col_widths = {"Award": 200, "Times Funded": 100, "Fund Rate (%)": 100,
                      "Game Win Rate (%)": 120, "Avg Gen Funded": 120, "Award Win Rate (%)": 130}
        tree = self._make_sortable_tree(self.content_parent, columns, col_widths)

        for row in rows:
            tree.insert("", "end", values=row)

        vsb = ttk.Scrollbar(self.content_parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True, padx=20)

        tk.Button(self.content_parent, text="Back", width=20, height=2,
                  command=self.milestone_award_stats).pack(pady=15)

    def card_stats(self):
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Card Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Individual Cards",
            width=20,
            height=2,
            command=self.view_card_stats
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Card Timing Histogram",
            width=20,
            height=2,
            command=self.view_card_timing_histogram
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Cost Distribution",
            width=20,
            height=2,
            command=self.card_cost_hist
        ).pack(pady=10)

        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.categorical_stats
        ).pack(pady=10)

    def view_individual_cards(self):
        #fill this out later
        return

    def card_cost_hist(self):
        self.clear_content()

        # --- Fetch Data ---
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT cost, type
            FROM cards
        """)

        results = cursor.fetchall()
        costs = [row[0] for row in results]
        card_type = [row[1] for row in results]

        event_costs  = [c for c, t in zip(costs, card_type) if t == "Event"]
        action_costs = [c for c, t in zip(costs, card_type) if t == "Action/Effect"]
        auto_costs   = [c for c, t in zip(costs, card_type) if t == "Automated"]

        conn.close()

        # --- Plot ---
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax = plt.subplots(figsize=(9,5), dpi=100)

        bins1d = np.linspace(min(costs), max(costs), max(costs)-min(costs) + 1)

        ax.hist([auto_costs, action_costs, event_costs], stacked = True, color = ['green', 'blue', 'red'], label = ['Automated', "Action/Effect", "Event"], bins = bins1d)

        ax.set_xlabel("Cost")
        ax.set_ylabel("Instances")
        ax.set_title(f"Distribution of Card Costs")
        ax.legend()

        fig.tight_layout()

        # --- Embed in Tkinter ---
        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Back",
            width=25,
            height=2,
            command=lambda: self.card_stats()
        ).pack(pady=10)


    def view_records(self):
        from collections import defaultdict

        self.clear_content()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # ==========================================================
        # SCROLLABLE PAGE SETUP
        # ==========================================================
        canvas = tk.Canvas(self.content_parent, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_parent, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas)

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Update scroll region on resize
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        # Page scroll function
        def _scroll_canvas(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _scroll_canvas)
        scroll_frame.bind("<MouseWheel>", _scroll_canvas)

        # ==========================================================
        # TABLE BUILDER
        # ==========================================================
        def build_table(parent, title, columns):
            frame = tk.Frame(parent)
            frame.pack(pady=20, fill="x")

            tk.Label(frame, text=title, font=("Arial", 14, "bold")).pack()

            table_frame = tk.Frame(frame)
            table_frame.pack()

            tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)

            vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=vsb.set)

            tree.pack(side="left", fill="x", expand=True)
            vsb.pack(side="right", fill="y")

            # Prevent page scrolling when over table
            def _scroll_tree(event):
                tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
                return "break"

            tree.bind("<MouseWheel>", _scroll_tree)

            return tree

        # ==========================================================
        # PLAYER RECORDS (with Milestones and Awards numeric)
        # ==========================================================
        columns = ("record", "value", "player", "game")
        player_table = build_table(scroll_frame, "Player Records", columns)

        for col in columns:
            player_table.heading(col, text=col.title())

        player_table.column("record", width=220)
        player_table.column("value", width=80, anchor="center")
        player_table.column("player", width=140, anchor="center")
        player_table.column("game", width=80, anchor="center")

        # Define records in order
        record_queries = [
            ("Final Points", "final_points"),
            ("Terraform Rating", "terraform_rating"),
            ("Milestones Funded", "milestones_funded"),
            ("Awards Points", "awards_points"),
            ("Milestones + Awards Points", "milestones_awards_points"),
            ("Card Points", "cards_points"),
            ("Greenery Points", "greenery_points"),
            ("City Points", "cities_points"),
            ("MC Production", "megacredits"),
            ("Steel Production", "steel"),
            ("Titanium Production", "titanium"),
            ("Plant Production", "plants"),
            ("Energy Production", "energy"),
            ("Heat Production", "heat"),
            ("Awards Funded", "awards_funded"),
            ("Colonies Built", "colonies")
        ]

        for name, column in record_queries:
            if column == "colonies":
                # Handle colonies
                cursor.execute(f"""
                    SELECT player_name, game_id, {column}
                    FROM final_scores
                    WHERE TRIM({column}) != ''
                """)
                rows = cursor.fetchall()
                totals = []
                for player, game_id, col_str in rows:
                    total = sum(int(x.split(":")[1]) for x in col_str.split(",")) if col_str else 0
                    totals.append((player, game_id, total))

                if not totals: continue

                max_val = max(x[2] for x in totals)
                first = True
                for player, game_id, total in totals:
                    if total == max_val:
                        cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                        game_number = cursor.fetchone()[0]
                        player_table.insert("", "end", values=(name if first else "", total, player, game_number))
                        first = False

            elif column == "milestones_funded":
                # Number of milestones funded
                cursor.execute("""
                    SELECT funded_by, game_id
                    FROM funded_milestones
                """)
                rows = cursor.fetchall()
                totals = defaultdict(list)
                for funded_by, game_id in rows:
                    if funded_by:
                        totals[(funded_by, game_id)].append(1)  # count each milestone

                if not totals: continue
                max_val = max(len(v) for v in totals.values())
                first = True
                for (player, game_id), milestones in totals.items():
                    if len(milestones) == max_val:
                        cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                        game_number = cursor.fetchone()[0]
                        player_table.insert("", "end", values=(name if first else "", len(milestones), player, game_number))
                        first = False

            elif column == "awards_points":
                # Award points = 5 per award, 2 per second-place award
                cursor.execute("""
                    SELECT player_name, game_id, awards, second_place_awards
                    FROM final_scores
                """)
                rows = cursor.fetchall()
                totals = defaultdict(int)
                for player, game_id, awards, second_awards in rows:
                    awards_list = awards.split(",") if awards else []
                    second_list = second_awards.split(",") if second_awards else []
                    points = len(awards_list) * 5 + len(second_list) * 2
                    totals[(player, game_id)] = points

                if not totals: continue
                max_val = max(totals.values())
                first = True
                for (player, game_id), points in totals.items():
                    if points == max_val:
                        cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                        game_number = cursor.fetchone()[0]
                        player_table.insert("", "end", values=(name if first else "", points, player, game_number))
                        first = False

            elif column == "milestones_awards_points":
                # Numeric: milestones *5 + awards points
                # Reuse the previous totals
                cursor.execute("""
                    SELECT funded_by, game_id
                    FROM funded_milestones
                """)
                milestone_rows = cursor.fetchall()
                milestone_totals = defaultdict(int)
                for funded_by, game_id in milestone_rows:
                    if funded_by:
                        milestone_totals[(funded_by, game_id)] += 5

                # Reuse award points from previous step
                combined_totals = defaultdict(int)
                for key in set(list(milestone_totals.keys()) + list(totals.keys())):
                    combined_totals[key] = milestone_totals.get(key, 0) + totals.get(key, 0)

                if not combined_totals: continue
                max_val = max(combined_totals.values())
                first = True
                for (player, game_id), val in combined_totals.items():
                    if val == max_val:
                        cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                        game_number = cursor.fetchone()[0]
                        player_table.insert("", "end", values=(name if first else "", val, player, game_number))
                        first = False

            elif column == "awards_funded":
                # Number of awards funded
                cursor.execute("""
                    SELECT funded_by, game_id
                    FROM funded_awards
                """)
                rows = cursor.fetchall()
                totals = defaultdict(list)
                for funded_by, game_id in rows:
                    if funded_by:
                        totals[(funded_by, game_id)].append(1)  # count each award

                if not totals: continue
                max_val = max(len(v) for v in totals.values())
                first = True
                for (player, game_id), awards in totals.items():
                    if len(awards) == max_val:
                        cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                        game_number = cursor.fetchone()[0]
                        player_table.insert("", "end", values=(name if first else "", len(awards), player, game_number))
                        first = False

            else:
                # Numeric columns (as before)
                cursor.execute(f"""
                    SELECT MAX(CAST({column} AS INTEGER))
                    FROM final_scores
                    WHERE TRIM({column}) != ''
                """)
                max_val = cursor.fetchone()[0]
                if max_val is None: continue

                cursor.execute(f"""
                    SELECT player_name, game_id, {column}
                    FROM final_scores
                    WHERE CAST({column} AS INTEGER) = ?
                """, (max_val,))
                rows = cursor.fetchall()
                first = True
                for player, game_id, value in rows:
                    cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                    game_number = cursor.fetchone()[0]
                    player_table.insert("", "end", values=(name if first else "", value, player, game_number))
                    first = False

        # -------------------------------
        # WORST PERFORMANCES TABLE
        # -------------------------------
        columns = ("record", "value", "player", "game")
        worst_table = build_table(scroll_frame, "Worst Performances", columns)

        for col in columns:
            worst_table.heading(col, text=col.title())

        worst_table.column("record", width=220)
        worst_table.column("value", width=80, anchor="center")
        worst_table.column("player", width=140, anchor="center")
        worst_table.column("game", width=80, anchor="center")

        worst_record_queries = [
            ("Final Points", "final_points"),
            ("Terraform Rating", "terraform_rating"),
            ("Card Points", "cards_points"),
            ("Greenery Points", "greenery_points"),
            ("City Points", "cities_points")
        ]

        for name, column in worst_record_queries:
            # Fetch all valid numeric values, excluding NULLs, empty strings, or strings with only spaces
            cursor.execute(f"""
                SELECT player_name, game_id, {column}
                FROM final_scores
                WHERE {column} IS NOT NULL AND TRIM({column}) != ''
            """)
            rows = cursor.fetchall()

            # Convert to integers and ignore invalid rows just in case
            valid_rows = []
            for player, game_id, value in rows:
                try:
                    valid_rows.append((player, game_id, int(value)))
                except (TypeError, ValueError):
                    continue

            if not valid_rows:
                continue

            # Find the minimum value
            min_val = min(x[2] for x in valid_rows)

            first = True
            for player, game_id, value in valid_rows:
                if value == min_val:
                    cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                    game_number = cursor.fetchone()[0]
                    worst_table.insert("", "end", values=(
                        name if first else "",
                        value,
                        player,
                        game_number
                    ))
                    first = False


        # ==========================================================
        # WORST PERFORMANCES BY WINNERS (only among winners)
        # ==========================================================
        columns = ("record", "value", "player", "game")
        worst_winner_table = build_table(scroll_frame, "Worst Performances by Winners", columns)

        for col in columns:
            worst_winner_table.heading(col, text=col.title())

        worst_winner_table.column("record", width=220)
        worst_winner_table.column("value", width=80, anchor="center")
        worst_winner_table.column("player", width=140, anchor="center")
        worst_winner_table.column("game", width=80, anchor="center")

        # Columns to track
        worst_winner_queries = [
            ("Final Points", "final_points"),
            ("Terraform Rating", "terraform_rating"),
            ("Milestones Funded", "milestones"),
            ("Awards Points", "awards_points"),
            ("Milestones + Awards Points", "milestones_awards_points"),
            ("Card Points", "cards_points"),
            ("Greenery Points", "greenery_points"),
            ("City Points", "cities_points"),
        ]

        # --------------------------
        # Fetch milestones and awards
        # --------------------------
        from collections import defaultdict

        # Milestones: count of funded milestones per player per game
        cursor.execute("SELECT game_id, funded_by FROM funded_milestones")
        milestones_rows = cursor.fetchall()
        milestones_dict = defaultdict(lambda: defaultdict(int))
        for game_id, funded_by in milestones_rows:
            if funded_by and funded_by.strip():
                milestones_dict[game_id][funded_by.strip()] += 1

        # Awards: points from awards (5 pts) + second place awards (2 pts)
        cursor.execute("SELECT game_id, player_name, awards, second_place_awards, is_winner FROM final_scores")
        awards_rows = cursor.fetchall()
        awards_dict = defaultdict(lambda: defaultdict(int))
        winners_set = defaultdict(set)  # keep track of winning players per game
        for game_id, player, awards_str, second_str, is_winner in awards_rows:
            if is_winner != 1:
                continue
            winners_set[game_id].add(player)
            total = 0
            if awards_str and awards_str.strip():
                total += 5 * len([x for x in awards_str.split(",") if x.strip()])
            if second_str and second_str.strip():
                total += 2 * len([x for x in second_str.split(",") if x.strip()])
            awards_dict[game_id][player] = total

        # --------------------------
        # Build worst records table
        # --------------------------
        for name, column in worst_winner_queries:
            rows_to_process = []

            if column == "milestones":
                # Use milestones_dict, only for winners
                for game_id, players in milestones_dict.items():
                    for player, count in players.items():
                        if player in winners_set.get(game_id, set()):
                            rows_to_process.append((player, game_id, count))
            elif column == "awards_points":
                for game_id, players in awards_dict.items():
                    for player, points in players.items():
                        rows_to_process.append((player, game_id, points))
            elif column == "milestones_awards_points":
                for game_id in winners_set:
                    for player in winners_set[game_id]:
                        milestone_points = 5 * milestones_dict[game_id].get(player, 0)
                        award_points = awards_dict[game_id].get(player, 0)
                        total_points = milestone_points + award_points
                        rows_to_process.append((player, game_id, total_points))
            else:
                # Numeric columns: only consider winners
                cursor.execute(f"""
                    SELECT player_name, game_id, {column}
                    FROM final_scores
                    WHERE is_winner = 1 AND {column} IS NOT NULL AND TRIM({column}) != ''
                """)
                numeric_rows = cursor.fetchall()
                for player, game_id, value in numeric_rows:
                    try:
                        rows_to_process.append((player, game_id, int(value)))
                    except (TypeError, ValueError):
                        continue

            if not rows_to_process:
                continue

            # Minimum value among winners
            min_val = min(x[2] for x in rows_to_process)
            first = True
            for player, game_id, value in rows_to_process:
                if value == min_val:
                    cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                    game_number = cursor.fetchone()[0]
                    worst_winner_table.insert("", "end", values=(
                        name if first else "",
                        value,
                        player,
                        game_number
                    ))
                    first = False

        

        # ==========================================================
        # GAME DURATION RECORDS
        # ==========================================================
        duration_table = build_table(scroll_frame, "Game Duration Records", ("record", "duration", "game", "map", "players"))
        duration_table.heading("record", text="Record")
        duration_table.heading("duration", text="Duration")
        duration_table.heading("game", text="Game #")
        duration_table.heading("map", text="Map")
        duration_table.heading("players", text="Players")

        cursor.execute("""
            SELECT g.game_id, g.game_number, g.map_id, g.start_time, MAX(gen.end_time), g.duration_minutes
            FROM games g
            LEFT JOIN generations gen ON g.game_id = gen.game_id
            GROUP BY g.game_id
        """)

        durations = []

        for game_id, game_number, map_id, start, end, duration_minutes in cursor.fetchall():

            duration_td = None

            # --- Priority 1: duration_minutes ---
            if duration_minutes is not None:
                try:
                    duration_td = timedelta(minutes=int(duration_minutes))
                except:
                    pass

            # --- Priority 2: ISO timestamps ---
            elif start and end:
                try:
                    duration_td = datetime.fromisoformat(end) - datetime.fromisoformat(start)
                except:
                    pass

            # --- Skip if neither worked ---
            if duration_td is None:
                continue

            # --- Get map name ---
            cursor.execute("SELECT name FROM maps WHERE map_id = ?", (map_id,))
            map_name = cursor.fetchone()[0]

            # --- Get players (from players_games) ---
            cursor.execute("""
                SELECT name
                FROM players_games
                WHERE game_id = ?
                ORDER BY name
            """, (game_id,))
            
            player_names = [row[0] for row in cursor.fetchall()]
            players_str = ", ".join(player_names)

            durations.append((duration_td, game_number, map_name, players_str))


        def format_duration(td: timedelta) -> str:
            total_minutes = int(td.total_seconds() // 60)
            hours = total_minutes // 60
            minutes = total_minutes % 60
            return f"{hours} Hours, {minutes} Minutes"


        if durations:
            longest = max(durations, key=lambda x: x[0])[0]
            shortest = min(durations, key=lambda x: x[0])[0]

            first = True
            for d, g, m, p in durations:
                if d == longest:
                    duration_table.insert(
                        "", "end",
                        values=("Longest Game Duration" if first else "", format_duration(d), g, m, p)
                    )
                    first = False

            first = True
            for d, g, m, p in durations:
                if d == shortest:
                    duration_table.insert(
                        "", "end",
                        values=("Shortest Game Duration" if first else "", format_duration(d), g, m, p)
                    )
                    first = False

        # ==========================================================
        # GENERATION RECORDS (use final_generation and map name)
        # ==========================================================
        gen_table = build_table(scroll_frame, "Generation Records", ("record", "generation", "game", "map"))
        gen_table.heading("record", text="Record")
        gen_table.heading("generation", text="Generation")
        gen_table.heading("game", text="Game #")
        gen_table.heading("map", text="Map")

        cursor.execute("""
            SELECT g.game_number, g.map_id, g.final_generation
            FROM games g
        """)
        gens = cursor.fetchall()
        # map_id → map_name
        gens = [(gnum, cursor.execute("SELECT name FROM maps WHERE map_id = ?", (mid,)).fetchone()[0], fg) for gnum, mid, fg in gens]

        if gens:
            longest = max(gens, key=lambda x: x[2])[2]
            shortest = min(gens, key=lambda x: x[2])[2]

            first = True
            for gnum, mname, gen in gens:
                if gen == longest:
                    gen_table.insert("", "end", values=("Longest Game" if first else "", gen, gnum, mname))
                    first = False

            first = True
            for gnum, mname, gen in gens:
                if gen == shortest:
                    gen_table.insert("", "end", values=("Shortest Game" if first else "", gen, gnum, mname))
                    first = False

        # ==========================================================
        # TERRAFORMING RECORDS (split into two tables)
        # ==========================================================

        from collections import defaultdict

        # --------------------------
        # Fetch all generations with parameters including maxxed flags
        # --------------------------
        cursor.execute("""
            SELECT g.game_number, g.map_id, gen.game_id, gen.gen_number,
                gen.temp, gen.oxygen, gen.oceans,
                gen.temp_maxxed, gen.oxygen_maxxed, gen.oceans_maxxed
            FROM generations gen
            JOIN games g ON gen.game_id = g.game_id
            ORDER BY gen.game_id, gen.gen_number
        """)
        rows = cursor.fetchall()

        games_dict = defaultdict(list)
        map_lookup = {}
        for gnum, map_id, game_id, gen, temp, oxy, oce, t_max, o_max, c_max in rows:
            cursor.execute("SELECT name FROM maps WHERE map_id = ?", (map_id,))
            map_name = cursor.fetchone()[0]
            games_dict[game_id].append(
                (gnum, map_name, gen, int(temp), int(oxy), int(oce),
                int(t_max), int(o_max), int(c_max))
            )
            map_lookup[game_id] = map_name

        # --------------------------
        # Track records
        # --------------------------
        temp_finish, oxy_finish, oce_finish = [], [], []           # Fewest gens to max
        temp_max_gen, oxy_max_gen, oce_max_gen = [], [], []        # Most gens to max
        temp_stag, oxy_stag, oce_stag = [], [], []                # Longest stagnation
        temp_jumps, oxy_jumps, oce_jumps = [], [], []             # Largest single-gen jumps
        total_jumps = []                                          # Total terraform jump

        for game_id, gens_list in games_dict.items():
            prev_temp = prev_oxy = prev_oce = None
            temp_streak = oxy_streak = oce_streak = 0
            temp_max_streak = oxy_max_streak = oce_max_streak = 0
            temp_maxed = oxy_maxed = oce_maxed = False
            temp_game_map = oxy_game_map = oce_game_map = ("", "")

            first_gen_temp = first_gen_oxy = first_gen_oce = None
            last_gen_temp = last_gen_oxy = last_gen_oce = None
            last_gnum_temp = last_gnum_oxy = last_gnum_oce = 0
            map_temp = map_oxy = map_oce = ""

            for gnum, map_name, gen, temp, oxy, oce, t_max, o_max, c_max in gens_list:
                # -------------------
                # Fewest gens to max
                # -------------------
                if t_max and not temp_maxed:
                    temp_finish.append((gen, gnum, map_name))
                    temp_maxed = True
                if o_max and not oxy_maxed:
                    oxy_finish.append((gen, gnum, map_name))
                    oxy_maxed = True
                if c_max and not oce_maxed:
                    oce_finish.append((gen, gnum, map_name))
                    oce_maxed = True

                # -------------------
                # Most gens to max (store total generations, last gen, gnum, map)
                # -------------------
                if first_gen_temp is None: first_gen_temp = gen
                if first_gen_oxy is None: first_gen_oxy = gen
                if first_gen_oce is None: first_gen_oce = gen
                if t_max and last_gen_temp is None:
                    last_gen_temp = gen
                    last_gnum_temp = gnum
                    map_temp = map_name
                if o_max and last_gen_oxy is None:
                    last_gen_oxy = gen
                    last_gnum_oxy = gnum
                    map_oxy = map_name
                if c_max and last_gen_oce is None:
                    last_gen_oce = gen
                    last_gnum_oce = gnum
                    map_oce = map_name

                # -------------------
                # Largest single-gen jumps
                # -------------------
                if prev_temp is not None: temp_jumps.append((temp - prev_temp, gen, gnum, map_name))
                if prev_oxy is not None: oxy_jumps.append((oxy - prev_oxy, gen, gnum, map_name))
                if prev_oce is not None: oce_jumps.append((oce - prev_oce, gen, gnum, map_name))
                if prev_temp is not None:
                    total_jump = int((temp - prev_temp)/2) + (oxy - prev_oxy) + (oce - prev_oce)
                    total_jumps.append((total_jump, gen, gnum, map_name))

                # -------------------
                # Longest stagnation before max
                # -------------------
                # Temperature
                if not temp_maxed:
                    if prev_temp is not None and temp == prev_temp:
                        temp_streak += 1
                    else:
                        temp_streak = 1
                    if temp_streak > temp_max_streak:
                        temp_max_streak = temp_streak
                        temp_game_map = (gnum, map_name)
                # Oxygen
                if not oxy_maxed:
                    if prev_oxy is not None and oxy == prev_oxy:
                        oxy_streak += 1
                    else:
                        oxy_streak = 1
                    if oxy_streak > oxy_max_streak:
                        oxy_max_streak = oxy_streak
                        oxy_game_map = (gnum, map_name)
                # Oceans
                if not oce_maxed:
                    if prev_oce is not None and oce == prev_oce:
                        oce_streak += 1
                    else:
                        oce_streak = 1
                    if oce_streak > oce_max_streak:
                        oce_max_streak = oce_streak
                        oce_game_map = (gnum, map_name)

                prev_temp, prev_oxy, prev_oce = temp, oxy, oce

            # -------------------
            # Append most gens to max
            # -------------------
            if first_gen_temp is not None and last_gen_temp is not None:
                temp_max_gen.append((last_gen_temp - first_gen_temp + 1, last_gen_temp, last_gnum_temp, map_temp))
            if first_gen_oxy is not None and last_gen_oxy is not None:
                oxy_max_gen.append((last_gen_oxy - first_gen_oxy + 1, last_gen_oxy, last_gnum_oxy, map_oxy))
            if first_gen_oce is not None and last_gen_oce is not None:
                oce_max_gen.append((last_gen_oce - first_gen_oce + 1, last_gen_oce, last_gnum_oce, map_oce))

            # -------------------
            # Append stagnation record
            # -------------------
            if temp_max_streak > 0: temp_stag.append((temp_max_streak, *temp_game_map))
            if oxy_max_streak > 0: oxy_stag.append((oxy_max_streak, *oxy_game_map))
            if oce_max_streak > 0: oce_stag.append((oce_max_streak, *oce_game_map))

        # --------------------------
        # TABLE 1: Global Parameter Records
        # --------------------------
        min_table = build_table(
            scroll_frame,
            "Global Parameter Records",
            ("record", "generations", "game", "map")
        )
        min_table.heading("record", text="Record")
        min_table.heading("generations", text="Generations")
        min_table.heading("game", text="Game #")
        min_table.heading("map", text="Map")

        def insert_record(name, data, func=max):
            if not data: return
            sample_len = len(data[0])
            record_val = func(x[0] for x in data)
            first = True
            for rec in data:
                if sample_len == 3:
                    val, gnum, map_name = rec
                    if val == record_val:
                        min_table.insert("", "end", values=(name if first else "", val, gnum, map_name))
                        first = False
                elif sample_len == 4:
                    val, last_gen, gnum, map_name = rec
                    if val == record_val:
                        min_table.insert("", "end", values=(name if first else "", val, gnum, map_name))
                        first = False

        # --------------------------
        # Insert records
        # --------------------------
        # Fewest / Most gens to max
        insert_record("Fewest Gens to Max Temperature", temp_finish, func=min)
        insert_record("Most Gens to Max Temperature", temp_max_gen, func=max)

        insert_record("Fewest Gens to Max Oxygen", oxy_finish, func=min)
        insert_record("Most Gens to Max Oxygen", oxy_max_gen, func=max)

        insert_record("Fewest Gens to Max Oceans", oce_finish, func=min)
        insert_record("Most Gens to Max Oceans", oce_max_gen, func=max)

        # Longest stagnation before max
        insert_record("Longest Temp Stagnation", temp_stag, func=max)
        insert_record("Longest Oxygen Stagnation", oxy_stag, func=max)
        insert_record("Longest Ocean Stagnation", oce_stag, func=max)

        # --------------------------
        # TABLE 2: Largest Single-Generation Jumps
        # --------------------------
        jump_table = build_table(
            scroll_frame,
            "Largest Single-Generation Jumps",
            ("record", "jump", "generation", "game", "map")
        )
        jump_table.heading("record", text="Record")
        jump_table.heading("jump", text="Jump Amount")
        jump_table.heading("generation", text="Generation #")
        jump_table.heading("game", text="Game #")
        jump_table.heading("map", text="Map")

        def insert_max_jump(name, data):
            if not data: return
            max_val = max(x[0] for x in data)
            first = True
            for jump, gen, game, map_name in data:
                if jump == max_val:
                    jump_table.insert("", "end", values=(name if first else "", jump, gen, game, map_name))
                    first = False

        # Insert jumps
        insert_max_jump("Largest Total Terraforming Steps", total_jumps)
        insert_max_jump("Largest Temp Jump", temp_jumps)
        insert_max_jump("Largest Oxygen Jump", oxy_jumps)
        insert_max_jump("Largest Ocean Jump", oce_jumps)

        # ==========================================================
        # CARD PLAY RECORDS (FROM players_generations)
        # ==========================================================
        cards_table = build_table(
            scroll_frame,
            "Card Play Records",
            ("record", "number", "player", "game")
        )

        for col in ("record", "number", "player", "game"):
            cards_table.heading(col, text=col.title())

        cards_table.column("record", width=240)
        cards_table.column("number", width=100, anchor="center")
        cards_table.column("player", width=140, anchor="center")
        cards_table.column("game", width=80, anchor="center")

        # -------------------------------
        # Get card points (for averages)
        # -------------------------------
        cursor.execute("""
            SELECT player_name, game_id, cards_points
            FROM final_scores
            WHERE cards_points IS NOT NULL AND TRIM(cards_points) != ''
        """)

        card_points_lookup = {}
        for player, game_id, pts in cursor.fetchall():
            try:
                card_points_lookup[(player, game_id)] = int(pts)
            except:
                continue

        # -------------------------------
        # Get FINAL (max gen) values
        # -------------------------------
        cursor.execute("""
            SELECT pg.game_id, g.game_number, pg.name,
                MAX(pg.gen_num),
                pg.green_cards, pg.blue_cards, pg.red_cards
            FROM players_generations pg
            JOIN games g ON pg.game_id = g.game_id
            GROUP BY pg.game_id, pg.name
        """)

        records = []

        for game_id, game_number, player, _, green, blue, red in cursor.fetchall():
            green = green or 0
            blue = blue or 0
            red = red or 0

            total = green + blue + red
            if total == 0:
                continue

            key = (player, game_id)

            # ---- Raw counts ----
            records.append(("Total Cards", total, player, game_number))

            # ---- Average points per card ----
            if key in card_points_lookup:
                avg = card_points_lookup[key] / total
                records.append(("Average Points per Card", avg, player, game_number))

            records.append(("Automated Cards", green, player, game_number))
            records.append(("Action/Effect Cards", blue, player, game_number))
            records.append(("Event Cards", red, player, game_number))

            # ---- Fractions ----
            records.append(("Automated Card Fraction", green / total, player, game_number))
            records.append(("Action/Effect Card Fraction", blue / total, player, game_number))
            records.append(("Event Card Fraction", red / total, player, game_number))


        # -------------------------------
        # Insert highest + lowest
        # -------------------------------
        def insert_card_records(name):
            subset = [r for r in records if r[0] == name]
            if not subset:
                return

            max_val = max(r[1] for r in subset)
            min_val = min(r[1] for r in subset)

            # Highest
            first = True
            for rec in subset:
                if rec[1] == max_val:
                    cards_table.insert("", "end", values=(
                        f"Highest {name}" if first else "",
                        round(rec[1], 3) if ("Fraction" in name or "Average" in name) else rec[1],
                        rec[2],
                        rec[3]
                    ))
                    first = False

            # Lowest
            first = True
            for rec in subset:
                if rec[1] == min_val:
                    cards_table.insert("", "end", values=(
                        f"Lowest {name}" if first else "",
                        round(rec[1], 3) if ("Fraction" in name or "Average" in name) else rec[1],
                        rec[2],
                        rec[3]
                    ))
                    first = False


        # -------------------------------
        # Order of records (controls display)
        # -------------------------------
        for name in [
            "Total Cards",
            "Average Points per Card",   # <-- NEW metric (your requested placement)
            "Automated Cards",
            "Action/Effect Cards",
            "Event Cards",
            "Automated Card Fraction",
            "Action/Effect Card Fraction",
            "Event Card Fraction"
        ]:
            insert_card_records(name)

                # ==========================================================
        # CARDS PER GENERATION RECORDS (DIFFERENCES)
        # ==========================================================
        gen_cards_table = build_table(
            scroll_frame,
            "Cards Per Generation Records",
            ("record", "number", "generation", "player", "game")
        )

        for col in ("record", "number", "generation", "player", "game"):
            gen_cards_table.heading(col, text=col.title())

        # -------------------------------
        # Fetch ordered generation data
        # -------------------------------
        cursor.execute("""
            SELECT pg.game_id, g.game_number, pg.name, pg.gen_num,
                   pg.green_cards, pg.blue_cards, pg.red_cards
            FROM players_generations pg
            JOIN games g ON pg.game_id = g.game_id
            ORDER BY pg.game_id, pg.name, pg.gen_num
        """)

        from collections import defaultdict

        prev = {}
        gen_records = []

        for game_id, game_number, player, gen, green, blue, red in cursor.fetchall():
            key = (player, game_id)

            green = green or 0
            blue = blue or 0
            red = red or 0

            if key in prev:
                prev_g, prev_b, prev_r = prev[key]

                d_green = green - prev_g
                d_blue = blue - prev_b
                d_red = red - prev_r
                total = d_green + d_blue + d_red

                gen_records.append(("Total Cards", total, gen, player, game_number))
                gen_records.append(("Automated Cards", d_green, gen, player, game_number))
                gen_records.append(("Action/Effect Cards", d_blue, gen, player, game_number))
                gen_records.append(("Event Cards", d_red, gen, player, game_number))

            prev[key] = (green, blue, red)

        # -------------------------------
        # Insert max records
        # -------------------------------
        def insert_gen_record(name):
            subset = [r for r in gen_records if r[0] == name]
            if not subset:
                return

            max_val = max(r[1] for r in subset)

            first = True
            for rec in subset:
                if rec[1] == max_val:
                    gen_cards_table.insert("", "end", values=(
                        f"Most {name}" if first else "",
                        rec[1],
                        rec[2],
                        rec[3],
                        rec[4]
                    ))
                    first = False

        for name in ["Total Cards", "Automated Cards", "Action/Effect Cards", "Event Cards"]:
            insert_gen_record(name)

        # ==========================================================
        # HIGHEST TAGS PLAYED
        # ==========================================================
        tag_table = build_table(
            scroll_frame,
            "Highest Tags Played",
            ("tag", "number", "player", "corporation", "game")
        )

        for col in ("tag", "number", "player", "corporation", "game"):
            tag_table.heading(col, text=col.title())

        tag_table.column("tag", width=120, anchor="center")
        tag_table.column("number", width=80, anchor="center")
        tag_table.column("player", width=140, anchor="center")
        tag_table.column("corporation", width=160, anchor="center")
        tag_table.column("game", width=80, anchor="center")

        tag_colors = {
            "building": "#805D3F",
            "space": "#5C5C5C",
            "city": "#989898",
            "power": "#B000DC",
            "plant": "#2EC530",
            "microbe": "#9FE549",
            "animal": "#35A112",
            "science": "#E1ED7B",
            "earth": "#00AA8E",
            "jovian": "#FCA523",
            "venus": "#30C1FF",
            "wild": "#FF00C3",
        }

        tag_names = [
            "building", "space", "city", "power", "plant", "microbe",
            "animal", "science", "earth", "jovian", "venus", "wild"
        ]

        def parse_tags(tag_string):
            if not tag_string:
                return []
            return [t.strip().lower() for t in tag_string.split(",")]

        # -------------------------------
        # Load corp + prelude tags
        # -------------------------------
        cursor.execute("SELECT name, tags FROM corporations")
        corp_tags_map = {name: tags for name, tags in cursor.fetchall()}

        cursor.execute("SELECT name, tags FROM preludes")
        prelude_tags_map = {name: tags for name, tags in cursor.fetchall()}

        # -------------------------------
        # Get all players_games rows
        # -------------------------------
        cursor.execute("""
            SELECT pg.game_id, g.game_number, pg.name, pg.corporation,
                   pg.prelude1, pg.prelude2, pg.prelude3
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
        """)
        player_rows = cursor.fetchall()

        # -------------------------------
        # Initialize counts
        # -------------------------------
        from collections import defaultdict

        tag_counts = defaultdict(lambda: {tag: 0 for tag in tag_names})
        player_meta = {}

        for game_id, game_number, player, corp, p1, p2, p3 in player_rows:
            key = (player, game_id)

            player_meta[key] = {
                "corp": corp,
                "game_number": game_number
            }

            # Corporation tags
            for tag in parse_tags(corp_tags_map.get(corp, "")):
                if tag in tag_counts[key]:
                    tag_counts[key][tag] += 1

            # Prelude tags
            for prelude in (p1, p2, p3):
                if not prelude:
                    continue
                for tag in parse_tags(prelude_tags_map.get(prelude, "")):
                    if tag in tag_counts[key]:
                        tag_counts[key][tag] += 1

        # -------------------------------
        # Add played card tags
        # -------------------------------
        cursor.execute("""
            SELECT pc.player, pc.game_number,
                   c.building, c.space, c.city, c.power, c.plant,
                   c.microbe, c.animal, c.science, c.earth,
                   c.jovian, c.venus, c.wild,
                   g.game_id
            FROM players_cards pc
            JOIN cards c ON pc.card = c.name
            JOIN games g ON pc.game_number = g.game_number
        """)

        def is_tag(val):
            try:
                return val is not None and int(val) > 0
            except:
                return False

        for row in cursor.fetchall():
            player = row[0]
            game_id = row[-1]
            key = (player, game_id)

            tag_values = row[2:-1]

            for tag, val in zip(tag_names, tag_values):
                if is_tag(val):
                    tag_counts[key][tag] += 1

        # -------------------------------
        # Find max per tag
        # -------------------------------
        max_per_tag = {tag: 0 for tag in tag_names}

        for counts in tag_counts.values():
            for tag in tag_names:
                max_per_tag[tag] = max(max_per_tag[tag], counts[tag])

        # -------------------------------
        # Insert into table
        # -------------------------------
        for tag in tag_names:
            max_val = max_per_tag[tag]
            first = True

            for (player, game_id), counts in tag_counts.items():
                if counts[tag] == max_val and max_val > 0:
                    meta = player_meta[(player, game_id)]

                    item_id = tag_table.insert("", "end", values=(
                        tag.capitalize() if first else "",
                        max_val,
                        player,
                        meta["corp"],
                        meta["game_number"]
                    ))
                    first = False
            # Apply color if defined
            if tag in tag_colors:
                tag_table.tag_configure(tag, background=tag_colors[tag])
                tag_table.item(item_id, tags=(tag,))

        # ==========================================================
        # NON-STANDARD RESOURCE RECORDS
        # ==========================================================
        resource_table = build_table(
            scroll_frame,
            "Non-Standard Resource Records",
            ("Resource", "Count", "Player", "Cards", "Game")
        )

        for col in ("Resource", "Count", "Player", "Cards", "Game"):
            resource_table.heading(col, text=col)

        resource_table.column("Resource", width=160, anchor="center")
        resource_table.column("Count", width=100, anchor="center")
        resource_table.column("Player", width=140, anchor="center")
        resource_table.column("Cards", width=400)
        resource_table.column("Game", width=100, anchor="center")

        # -------------------------------
        # Resource colors
        # -------------------------------
        resource_colors = {
            "microbe": "#9FE549",
            "animal": "#35A112",
            "science": "#E1ED7B",
            "fighter": "#869BB9",
            "camp": "#E97C4A",
            "floater": "#F9D625",
        }

        # -------------------------------
        # Fetch data (cards + corps + preludes)
        # -------------------------------
        res_pg, sources_pg, best_single = self._collect_resource_data(cursor)

        # Summarise totals
        total_by_player_game = {k: sum(v.values()) for k, v in res_pg.items()}

        # ==========================================================
        # INSERT: TOTAL RESOURCES (TOP)
        # ==========================================================
        if total_by_player_game:
            max_total = max(total_by_player_game.values())
            first = True
            for (player, game_number), total in total_by_player_game.items():
                if total == max_total:
                    src = ", ".join(sorted(set(sources_pg[(player, game_number)])))
                    resource_table.insert("", "end", values=(
                        "Total" if first else "", total, player, src, game_number
                    ))
                    first = False

        # ==========================================================
        # INSERT: SINGLE SOURCE RECORD (GLOBAL)
        # ==========================================================
        if best_single:
            item_id = resource_table.insert("", "end", values=(
                "Single Source",
                best_single["count"],
                best_single["player"],
                best_single["source"],
                best_single["game"]
            ))
            rt = best_single["type"]
            if rt in resource_colors:
                resource_table.tag_configure("single_src", background=resource_colors[rt])
                resource_table.item(item_id, tags=("single_src",))

        # ==========================================================
        # INSERT: BEST TOTAL PER RESOURCE TYPE
        # ==========================================================
        best_per_resource = {}
        for (player, game_number), type_counts in res_pg.items():
            for rt, total in type_counts.items():
                if rt not in best_per_resource or total > best_per_resource[rt]["total"]:
                    best_per_resource[rt] = {
                        "total": total, "player": player, "game": game_number,
                        "sources": sources_pg[(player, game_number)]
                    }

        for rt, data in best_per_resource.items():
            src_str  = ", ".join(sorted(set(data["sources"])))
            item_id  = resource_table.insert("", "end", values=(
                rt.capitalize(), data["total"], data["player"], src_str, data["game"]
            ))
            if rt in resource_colors:
                resource_table.tag_configure(rt, background=resource_colors[rt])
                resource_table.item(item_id, tags=(rt,))

        # ==========================================================
        # POINT MARGINS RECORDS
        # ==========================================================
        columns = ("record", "value", "winner", "winner_points", "game")
        margin_table = build_table(scroll_frame, "Point Margins Records", columns)

        for col in columns:
            margin_table.heading(col, text=col.replace("_", " ").title())

        margin_table.column("record", width=220)
        margin_table.column("value", width=100, anchor="center")
        margin_table.column("winner", width=140, anchor="center")
        margin_table.column("winner_points", width=100, anchor="center")
        margin_table.column("game", width=80, anchor="center")

        # Fetch all final scores
        cursor.execute("""
            SELECT game_id, player_name, final_points, is_winner
            FROM final_scores
        """)
        final_scores = cursor.fetchall()

        from collections import defaultdict
        import statistics

        # Organize scores by game
        games_scores = defaultdict(list)
        for game_id, player, points, is_winner in final_scores:
            if points is not None and points != "":
                games_scores[game_id].append((player, int(points)))

        # Prepare records
        largest_margin = []
        smallest_margin = []
        largest_spread = []
        smallest_spread = []

        for game_id, scores in games_scores.items():
            scores_sorted = sorted(scores, key=lambda x: x[1], reverse=True)
            winner, winner_points = scores_sorted[0]
            if len(scores_sorted) > 1:
                runner_up_points = scores_sorted[1][1]
                margin = winner_points - runner_up_points
            else:
                margin = winner_points  # only one player, margin = score

            # Std deviation of final points
            points_list = [s[1] for s in scores_sorted]
            std = statistics.stdev(points_list) if len(points_list) > 1 else 0

            largest_margin.append((margin, winner_points, winner, game_id))
            smallest_margin.append((margin, winner_points, winner, game_id))
            largest_spread.append((int(std * 100) / 100.0, winner_points, winner, game_id))
            smallest_spread.append((int(std * 100) / 100.0, winner_points, winner, game_id))

        # Determine max/min
        def insert_records(name, data, key_func, reverse=True):
            if not data:
                return
            best_val = key_func(max(data, key=key_func) if reverse else min(data, key=key_func))
            first = True
            for val, winner_points, winner, game_id in data:
                if key_func((val, winner_points, winner, game_id)) == best_val:
                    cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
                    game_number = cursor.fetchone()[0]
                    margin_table.insert("", "end", values=(
                        name if first else "",
                        val,
                        winner,
                        winner_points,
                        game_number
                    ))
                    first = False

        insert_records("Largest Win Margin", largest_margin, lambda x: x[0], reverse=True)
        insert_records("Smallest Win Margin", smallest_margin, lambda x: x[0], reverse=False)
        insert_records("Largest Final Points Spread", largest_spread, lambda x: x[0], reverse=True)
        insert_records("Smallest Final Points Spread", smallest_spread, lambda x: x[0], reverse=False)

        # --------------------------
        # Highest & Lowest Scoring Game (average final score)
        # --------------------------
        score_records = []
        for game_id, entries in games_scores.items():
            avg_score = sum(p for _, p in entries) / len(entries)
            winner_name, winner_pts = max(entries, key=lambda x: x[1])
            
            # Get game number
            cursor.execute("SELECT game_number FROM games WHERE game_id = ?", (game_id,))
            game_number = cursor.fetchone()[0]

            score_records.append((avg_score, winner_name, winner_pts, game_number))


        # Insert Lowest Scoring Game
        min_avg = min(score_records, key=lambda x: x[0])[0]
        first = True
        for avg, winner, winner_pts, gnum in score_records:
            if avg == min_avg:
                margin_table.insert(
                    "", 0, values=("Lowest Average Score" if first else "", round(avg, 2), winner, winner_pts, gnum)
                )
                first = False

        # Insert Highest Scoring Game
        max_avg = max(score_records, key=lambda x: x[0])[0]
        first = True
        for avg, winner, winner_pts, gnum in score_records:
            if avg == max_avg:
                margin_table.insert(
                    "", 0, values=("Highest Average Score" if first else "", round(avg, 2), winner, winner_pts, gnum)
                )
                first = False

        # ==========================================================
        # BOARD RECORDS - GAME TOTALS
        # ==========================================================
        board_game_table = build_table(
            scroll_frame,
            "Board Records – Game Totals",
            ("record", "value", "game")
        )
        for col in ("record", "value", "game"):
            board_game_table.heading(col, text=col.title())
        board_game_table.column("record", width=280)
        board_game_table.column("value", width=100, anchor="center")
        board_game_table.column("game", width=80, anchor="center")

        SPACE_CITY_CARDS = [
            'Ganymede Colony', 'Phobos Space Haven', 'Luna Metropolis',
            'Dawn City', 'Maxwell Base', 'Stratopolis', 'Stanford Torus'
        ]
        sc_placeholders = ','.join('?' * len(SPACE_CITY_CARDS))
        HEX_NEIGHBORS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]

        cursor.execute("SELECT DISTINCT game_number FROM tiles")
        tile_games = [r[0] for r in cursor.fetchall()]

        game_totals = {}
        for gn in tile_games:
            cursor.execute("""
                SELECT tile_type, COUNT(*) FROM tiles
                WHERE game_number = ? AND owner IS NOT NULL AND TRIM(owner) != ''
                GROUP BY tile_type
            """, (gn,))
            type_counts = dict(cursor.fetchall())
            cursor.execute(f"""
                SELECT COUNT(*) FROM players_cards
                WHERE game_number = ? AND card IN ({sc_placeholders})
            """, (gn, *SPACE_CITY_CARDS))
            sc_count = cursor.fetchone()[0]
            game_totals[gn] = {
                'tiles':        sum(v for k, v in type_counts.items() if k != 'Reserved'),
                'greeneries':   type_counts.get('Greenery', 0),
                'cities':       type_counts.get('City', 0) + type_counts.get('Capital', 0) + sc_count,
                'specials':     type_counts.get('Special', 0),
                'space_cities': sc_count,
                'reserved':     type_counts.get('Reserved', 0),
            }

        def insert_board_game_record(label, key, reverse=True):
            data = [(gn, v[key]) for gn, v in game_totals.items()]
            if not data:
                return
            best = max(v for _, v in data) if reverse else min(v for _, v in data)
            first = True
            for gn, val in data:
                if val == best:
                    board_game_table.insert("", "end", values=(label if first else "", val, gn))
                    first = False

        for lbl, key, rev in [
            ("Most Tiles Total",    "tiles",        True),
            ("Least Tiles Total",   "tiles",        False),
            ("Most Greeneries",     "greeneries",   True),
            ("Least Greeneries",    "greeneries",   False),
            ("Most Cities",         "cities",       True),
            ("Least Cities",        "cities",       False),
            ("Most Special Tiles",  "specials",     True),
            ("Least Special Tiles", "specials",     False),
            ("Most Space Cities",   "space_cities", True),
            ("Least Space Cities",  "space_cities", False),
            ("Most Reserved Areas", "reserved",     True),
        ]:
            insert_board_game_record(lbl, key, rev)

        # ==========================================================
        # BOARD RECORDS - PLAYER RECORDS
        # ==========================================================
        board_player_table = build_table(
            scroll_frame,
            "Board Records – Player Records",
            ("record", "value", "player", "game")
        )
        for col in ("record", "value", "player", "game"):
            board_player_table.heading(col, text=col.title())
        board_player_table.column("record", width=280)
        board_player_table.column("value", width=100, anchor="center")
        board_player_table.column("player", width=140, anchor="center")
        board_player_table.column("game", width=80, anchor="center")

        player_tile_records = {}
        for gn in tile_games:
            cursor.execute("""
                SELECT q, r, tile_type, owner FROM tiles
                WHERE game_number = ? AND owner IS NOT NULL AND TRIM(owner) != ''
            """, (gn,))
            tile_rows = cursor.fetchall()

            cursor.execute("""
                SELECT q, r FROM tiles WHERE game_number = ? AND tile_type = 'Greenery'
            """, (gn,))
            all_greens = set(cursor.fetchall())

            cursor.execute(f"""
                SELECT player, COUNT(*) FROM players_cards
                WHERE game_number = ? AND card IN ({sc_placeholders})
                GROUP BY player
            """, (gn, *SPACE_CITY_CARDS))
            sc_counts = dict(cursor.fetchall())

            by_owner = defaultdict(list)
            by_owner_set = defaultdict(set)
            for q, r, ttype, owner in tile_rows:
                by_owner[owner].append((q, r, ttype))
                by_owner_set[owner].add((q, r))

            for player, tlist in by_owner.items():
                reserved = sum(1 for _, _, t in tlist if t == 'Reserved')
                nr_coords = [(q, r) for q, r, t in tlist if t != 'Reserved']
                nr_set = set(nr_coords)
                greeneries = sum(1 for _, _, t in tlist if t == 'Greenery')
                cities = sum(1 for _, _, t in tlist if t in ('City', 'Capital')) + sc_counts.get(player, 0)
                specials = sum(1 for _, _, t in tlist if t == 'Special')

                # BFS to find largest connected component (excluding Reserved)
                visited = set()
                largest = 0
                for coord in nr_coords:
                    if coord in visited:
                        continue
                    queue = [coord]
                    visited.add(coord)
                    size = 0
                    while queue:
                        cq, cr = queue.pop()
                        size += 1
                        for dq, dr in HEX_NEIGHBORS:
                            nb = (cq + dq, cr + dr)
                            if nb in nr_set and nb not in visited:
                                visited.add(nb)
                                queue.append(nb)
                    largest = max(largest, size)

                isolated = sum(
                    1 for cq, cr in nr_coords
                    if not any((cq + dq, cr + dr) in nr_set for dq, dr in HEX_NEIGHBORS)
                )

                city_coords = [(q, r) for q, r, t in tlist if t in ('City', 'Capital')]
                if city_coords:
                    adj_greens = sum(
                        1 for cq, cr in city_coords
                        for dq, dr in HEX_NEIGHBORS
                        if (cq + dq, cr + dr) in all_greens
                    )
                    avg_city_adj = adj_greens / len(city_coords)
                else:
                    avg_city_adj = None

                player_tile_records[(player, gn)] = {
                    'tiles':        len(nr_coords),
                    'greeneries':   greeneries,
                    'cities':       cities,
                    'specials':     specials,
                    'space_cities': sc_counts.get(player, 0),
                    'consecutive':  largest,
                    'isolated':     isolated,
                    'avg_city_adj': avg_city_adj,
                    'reserved':     reserved,
                }

        def insert_board_player_record(label, key, reverse=True):
            data = [
                (player, gn, vals[key])
                for (player, gn), vals in player_tile_records.items()
                if vals[key] is not None
            ]
            if not data:
                return
            best = max(v for _, _, v in data) if reverse else min(v for _, _, v in data)
            first = True
            for player, gn, val in data:
                if val == best:
                    display = round(val, 2) if isinstance(val, float) else val
                    board_player_table.insert("", "end", values=(label if first else "", display, player, gn))
                    first = False

        for lbl, key, rev in [
            ("Most Tiles",              "tiles",        True),
            ("Most Greeneries",         "greeneries",   True),
            ("Most Cities",             "cities",       True),
            ("Most Special Tiles",      "specials",     True),
            ("Most Space Cities",       "space_cities", True),
            ("Longest Connected Group", "consecutive",  True),
            ("Most Isolated Tiles",     "isolated",     True),
            ("Best Avg City Adjacency", "avg_city_adj", True),
            ("Most Reserved Areas",     "reserved",     True),
        ]:
            insert_board_player_record(lbl, key, rev)

        # ==========================================================
        # MAP RECORDS
        # ==========================================================
        map_table = build_table(
            scroll_frame,
            "Map Records",
            ("map", "record", "value", "player", "game")
        )
        for col, w in [("map", 160), ("record", 220), ("value", 90), ("player", 130), ("game", 70)]:
            map_table.heading(col, text=col.title())
            map_table.column(col, width=w, anchor="center")

        # Fetch per-player-per-map stats in one query
        cursor.execute("""
            SELECT m.name AS map_name,
                   pg.name AS player,
                   g.game_number,
                   g.final_generation,
                   g.winner,
                   CAST(fs.final_points AS INTEGER) AS pts
            FROM players_games pg
            JOIN games g  ON pg.game_id = g.game_id
            JOIN maps m   ON g.map_id  = m.map_id
            LEFT JOIN final_scores fs
                ON fs.game_id = g.game_id AND fs.player_name = pg.name
            WHERE fs.final_points IS NOT NULL
            ORDER BY m.name, pg.name, g.game_number
        """)
        from collections import defaultdict as _dd2
        # Aggregate per (map, player)
        _mp_games  = _dd2(list)   # (map, player) -> [(game_number, pts, is_win)]
        _map_games = _dd2(list)   # map -> [(game_number, final_gen)]
        for row in cursor.fetchall():
            map_name, player, gn, final_gen, winner, pts = row
            _mp_games[(map_name, player)].append((gn, pts, winner == player))
            if final_gen and (gn, final_gen) not in _map_games[map_name]:
                _map_games[map_name].append((gn, final_gen))

        # Maps in order of most games played
        all_maps = sorted(_map_games.keys(), key=lambda m: -len(_map_games[m]))

        for map_name in all_maps:
            first_map = True
            def add_row(record, value, player, game, disp_map=True):
                nonlocal first_map
                map_display = map_name if first_map and disp_map else ""
                map_table.insert("", "end", values=(map_display, record, value, player, game))
                first_map = False

            # 1. Most wins
            wins_by_player = {}
            for (mn, p), entries in _mp_games.items():
                if mn == map_name:
                    wins_by_player[p] = sum(1 for _, _, w in entries if w)
            if wins_by_player:
                best_wins = max(wins_by_player.values())
                if best_wins > 0:
                    for p, w in wins_by_player.items():
                        if w == best_wins:
                            add_row("Most Wins", best_wins, p, "–")

            # 2. Highest win rate (min 3 games on map)
            rate_by_player = {}
            for (mn, p), entries in _mp_games.items():
                if mn == map_name and len(entries) >= 3:
                    rate_by_player[p] = sum(1 for _, _, w in entries if w) / len(entries)
            if rate_by_player:
                best_rate = max(rate_by_player.values())
                for p, r in rate_by_player.items():
                    if r == best_rate:
                        pct = f"{round(r*100, 1)}%"
                        add_row("Best Win Rate (3+ games)", pct, p, "–")

            # 3. Highest score on this map
            all_scores = []
            for (mn, p), entries in _mp_games.items():
                if mn == map_name:
                    for gn, pts, _ in entries:
                        if pts: all_scores.append((pts, p, gn))
            if all_scores:
                best_pts = max(s[0] for s in all_scores)
                for pts, p, gn in all_scores:
                    if pts == best_pts:
                        add_row("Highest Score", best_pts, p, gn)

            # 4. Highest average score (min 3 games)
            avg_score_by_player = {}
            for (mn, p), entries in _mp_games.items():
                if mn == map_name and len(entries) >= 3:
                    scores = [pts for _, pts, _ in entries if pts]
                    if scores:
                        avg_score_by_player[p] = sum(scores) / len(scores)
            if avg_score_by_player:
                best_avg = max(avg_score_by_player.values())
                for p, avg in avg_score_by_player.items():
                    if avg == best_avg:
                        add_row("Best Avg Score (3+ games)", round(best_avg, 1), p, "–")

            # 5. Longest game (most generations)
            if _map_games[map_name]:
                max_gen = max(_map_games[map_name], key=lambda x: x[1])
                min_gen = min(_map_games[map_name], key=lambda x: x[1])
                add_row("Most Generations", max_gen[1], "–", max_gen[0])
                add_row("Fewest Generations", min_gen[1], "–", min_gen[0])

            # 6. Most games played on this map
            games_by_player = {p: len(e) for (mn, p), e in _mp_games.items() if mn == map_name}
            if games_by_player:
                most = max(games_by_player.values())
                for p, n in games_by_player.items():
                    if n == most:
                        add_row("Most Games Played", most, p, "–")

        # ==========================================================
        # DOUBLE CLICK HANDLER
        # ==========================================================
        # ==========================================================
        # TURMOIL RECORDS
        # ==========================================================
        turmoil_table = build_table(scroll_frame, "Turmoil Records – Player Records",
                                    ("record", "value", "player", "game"))
        for col in ("record", "value", "player", "game"):
            turmoil_table.heading(col, text=col.title())
        turmoil_table.column("record", width=280)
        turmoil_table.column("value", width=80, anchor="center")
        turmoil_table.column("player", width=140, anchor="center")
        turmoil_table.column("game", width=80, anchor="center")

        cursor.execute("SELECT game_id, game_number FROM games")
        _gid_to_gnum = {r[0]: r[1] for r in cursor.fetchall()}

        def _insert_turmoil(label, entries):
            if not entries:
                return
            best = max(v for v, _, _ in entries)
            first = True
            for val, player, game in entries:
                if val == best:
                    turmoil_table.insert("", "end", values=(
                        label if first else "", val, player, game
                    ))
                    first = False

        # ── Most Chairmen (Single Game) ──────────────────────────────
        # Count how many gens a player held the chairman role within a game
        cursor.execute("""
            SELECT chairman, game_id, COUNT(*) as cnt
            FROM generations
            WHERE chairman IS NOT NULL AND chairman != ''
              AND chairman NOT IN ('None','Neutral')
            GROUP BY game_id, chairman
        """)
        _insert_turmoil("Most Chairmen (Single Game)",
                        [(cnt, chair, _gid_to_gnum.get(gid, "?"))
                         for chair, gid, cnt in cursor.fetchall()])

        # ── Party leader helpers ──────────────────────────────────────
        cursor.execute("""
            SELECT game_id, gen_number, party_leaders FROM generations
            WHERE party_leaders IS NOT NULL AND party_leaders != ''
        """)
        _ldr_game  = defaultdict(lambda: defaultdict(int))  # gid->player->sum-gens
        _ldr_gen   = []                                      # (count, player, gnum)
        for _gid, _gn, _ls in cursor.fetchall():
            _gc = defaultdict(int)
            for _pt in _ls.split(","):
                if ":" in _pt:
                    _, _ldr = _pt.split(":", 1)
                    if _ldr and _ldr not in ("None", "Neutral", ""):
                        _ldr_game[_gid][_ldr] += 1
                        _gc[_ldr] += 1
            for _p, _c in _gc.items():
                _ldr_gen.append((_c, _p, _gid_to_gnum.get(_gid, "?")))

        _insert_turmoil("Most Party Leaders (Single Game)",
                        [(_ldr_game[gid][p], p, _gid_to_gnum.get(gid, "?"))
                         for gid in _ldr_game for p in _ldr_game[gid]])
        _insert_turmoil("Most Party Leaders (Single Generation)", _ldr_gen)

        # ── Delegate helpers ──────────────────────────────────────────
        cursor.execute("""
            SELECT name, game_id, delegates FROM players_generations
            WHERE delegates IS NOT NULL AND delegates != ''
        """)
        _del_game        = defaultdict(lambda: defaultdict(int))  # gid->player->total
        _del_gen         = []                                      # (total, player, gnum)
        _del_party_game  = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))  # gid->player->party->sum
        _del_party_gen   = []                                      # (count, player, gnum)

        cursor.execute("""
            SELECT name, game_id, gen_num, delegates FROM players_generations
            WHERE delegates IS NOT NULL AND delegates != ''
        """)
        for _nm, _gid, _gn, _dstr in cursor.fetchall():
            _gen_total = 0
            for _pt in _dstr.split(","):
                if ":" in _pt:
                    _pty, _cs = _pt.split(":", 1)
                    try:
                        _cv = int(_cs)
                    except:
                        continue
                    _gen_total += _cv
                    _del_party_game[_gid][_nm][_pty] += _cv
                    _del_party_gen.append((_cv, _nm, _gid_to_gnum.get(_gid, "?")))
            if _gen_total:
                _del_gen.append((_gen_total, _nm, _gid_to_gnum.get(_gid, "?")))
                _del_game[_gid][_nm] += _gen_total

        _insert_turmoil("Most Delegates (Single Game)",
                        [(_del_game[gid][p], p, _gid_to_gnum.get(gid, "?"))
                         for gid in _del_game for p in _del_game[gid]])
        _insert_turmoil("Most Delegates (Single Generation)", _del_gen)

        _insert_turmoil("Most Delegates in a Single Party (Single Game)",
                        [(_del_party_game[gid][p][pty], p, _gid_to_gnum.get(gid, "?"))
                         for gid in _del_party_game
                         for p in _del_party_game[gid]
                         for pty in _del_party_game[gid][p]])
        _insert_turmoil("Most Delegates in a Single Party (Single Generation)",
                        _del_party_gen)

        def on_row_click(event):
            tree = event.widget
            selected = tree.selection()
            if not selected:
                return

            row = tree.item(selected[0])
            values = row["values"]

            # Find the column index for "Game #"
            game_col_index = tree["columns"].index("game")  # always gets the Game # column
            game_number = values[game_col_index]

            if str(game_number).lstrip("-").isdigit():
                self.view_single_game(int(game_number), origin="Records")

        # Bind to all relevant tables
        for table in (player_table, duration_table, gen_table, min_table, jump_table, margin_table, worst_table, worst_winner_table, board_game_table, board_player_table, map_table, turmoil_table):
            table.bind("<Double-1>", on_row_click)

        conn.close()

        # ==========================================================
        # BACK BUTTON
        # ==========================================================
        tk.Button(scroll_frame, text="Back", command=self.main_menu).pack(pady=30)

    def view_ask_ai(self):
        import threading
        import queue as q_module
        import json
        import os

        self.clear_content()
        self.set_background(os.path.join(ASSETS_PATH, "tharsis.jpg"))

        # ── API key bar ──────────────────────────────────────────────
        top = tk.Frame(self.content_parent, bg="#111111")
        top.place(x=0, y=0, width=1200, height=40)

        tk.Label(top, text="API Key:", bg="#111111", fg="white",
                 font=("Arial", 10)).pack(side="left", padx=(10, 4))

        api_key_var = tk.StringVar(value=os.environ.get("ANTHROPIC_API_KEY", ""))
        api_entry = tk.Entry(top, textvariable=api_key_var, width=55, show="*",
                             font=("Arial", 10))
        api_entry.pack(side="left")

        tk.Button(top, text="Back", command=self.main_menu,
                  bg="#333", fg="white").pack(side="right", padx=10)

        # ── Chat display ─────────────────────────────────────────────
        chat_frame = tk.Frame(self.content_parent, bg="#0d0d1a")
        chat_frame.place(x=0, y=40, width=1182, height=490)

        chat_display = tk.Text(
            chat_frame, wrap="word", state="disabled",
            font=("Arial", 11), bg="#0d0d1a", fg="#e0e0e0",
            padx=12, pady=8, relief="flat"
        )
        vsb = tk.Scrollbar(chat_frame, command=chat_display.yview)
        chat_display.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        chat_display.pack(fill="both", expand=True)

        chat_display.tag_configure("label",     foreground="#ffd700", font=("Arial", 11, "bold"))
        chat_display.tag_configure("user",      foreground="#7ec8e3", font=("Arial", 11))
        chat_display.tag_configure("assistant", foreground="#e0e0e0", font=("Arial", 11))
        chat_display.tag_configure("tool",      foreground="#77dd77", font=("Arial", 10, "italic"))
        chat_display.tag_configure("error",     foreground="#ff6b6b", font=("Arial", 10, "italic"))

        # ── Input bar ────────────────────────────────────────────────
        input_frame = tk.Frame(self.content_parent, bg="#1a1a2e")
        input_frame.place(x=0, y=530, width=1200, height=70)

        input_var = tk.StringVar()
        input_entry = tk.Entry(input_frame, textvariable=input_var,
                               font=("Arial", 12), bg="#2a2a3e", fg="white",
                               insertbackground="white", relief="flat")
        input_entry.place(x=10, y=15, width=1080, height=38)

        send_btn = tk.Button(input_frame, text="Send", width=10,
                             bg="#4a7fa5", fg="white", font=("Arial", 11, "bold"),
                             relief="flat")
        send_btn.place(x=1100, y=15, width=90, height=38)

        # ── Shared state ─────────────────────────────────────────────
        messages = []
        ui_queue = q_module.Queue()

        SYSTEM_PROMPT = """You are an AI assistant analysing a Terraforming Mars board-game tracking database. \
The regular players are: Ryan, Logan, Evan F, Evan M, Derrick, Mike, James, Alex (and occasional others). \
Games are numbered sequentially with game_number. Use your run_query tool to explore the data before answering.

DATABASE SCHEMA
===============
games (58 rows)
  game_id, game_number, date, map_id, game_type, expansions, num_players,
  start_time, end_time, duration_minutes, final_generation, winner, selected_colonies_list

players_games (200 rows)  -- one row per player per game
  game_id, name, color, corporation, cards_kept, prelude1, prelude2, prelude3,
  colony (starting colony), start_position

final_scores (200 rows)  -- end-game scores per player per game
  game_id, player_name,
  megacredits, steel, titanium, plants, energy, heat,  -- production
  colonies (TEXT: "name:count,..."),
  terraform_rating, awards (TEXT: comma-sep names), second_place_awards (TEXT),
  cards_points, greenery_points, cities_points, final_points, is_winner

players_generations (842 rows)  -- per-gen snapshot
  game_id, gen_num, name, tr (terraform rating),
  colonies, colonies_visited, trade_fleets,
  red_cards (events), green_cards (automated), blue_cards (actions/effects)

generations (364 rows)  -- global parameters per generation
  game_number, gen_number, temp, oxygen, oceans, venus,
  temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed,
  start_time, end_time, duration_seconds, game_id

players_cards (2114 rows)  -- cards played per player
  game_number, player, card, generation (when played), resources (on card), type

tiles (1164 rows)  -- final board state (only games with tile data)
  game_number, q, r (hex axial coords),
  tile_type (Ocean/Greenery/City/Special/Capital),
  owner (player name, NULL for oceans), special_type

tiles_generations (4113 rows)  -- board state per generation
  game_number, generation, q, r, tile_type, owner, special_type

cards (354 rows)  -- card reference
  name, type, expansion, cost, building/space/city/power/plant/microbe/animal/science/earth/jovian/venus/wild (tag counts),
  vp, resource (resource type), vp_per

corporations (38 rows)  -- corp reference
  name, expansion, tags, starting_mc, starting_prod, starting_resources

preludes (60 rows)  -- prelude reference
  name, expansion, tags, production, resources, draw, tiles, global_parameters, terraform_rating, action, effect

funded_milestones (171 rows)
  game_id, milestone_name, funded_by, generation

funded_awards (157 rows)
  game_id, award_name, funded_by, generation

maps (7 rows) -- map_id: Tharsis, Elysium, Hellas, etc.

NOTES
=====
- game_id and game_number are DIFFERENT. Use game_number as the human label.
- Join games and final_scores/players_games on game_id.
- Hex adjacency: neighbors of (q,r) are (q+1,r),(q-1,r),(q,r+1),(q,r-1),(q+1,r-1),(q-1,r+1).
- Only some games have tile data — check tiles table.
- When computing win rates use COUNT(*) carefully to handle uneven game counts per player.
- awards / second_place_awards are comma-separated strings; split them in SQL with INSTR or bring them to Python.
"""

        # ── Helpers ──────────────────────────────────────────────────
        def append_text(text, tag="assistant"):
            chat_display.configure(state="normal")
            chat_display.insert("end", text, tag)
            chat_display.configure(state="disabled")
            chat_display.see("end")

        def run_query(sql):
            sql_stripped = sql.strip()
            upper = sql_stripped.upper().lstrip("(")
            if not (upper.startswith("SELECT") or upper.startswith("WITH")):
                return "Error: only SELECT / WITH queries are permitted."
            try:
                conn = sqlite3.connect(DB_NAME)
                cur = conn.cursor()
                cur.execute(sql_stripped)
                rows = cur.fetchall()
                cols = [d[0] for d in cur.description] if cur.description else []
                conn.close()
            except Exception as exc:
                return f"Query error: {exc}"
            if not rows:
                return "(no rows returned)"
            col_widths = [max(len(str(c)), max((len(str(r[i])) for r in rows), default=0))
                          for i, c in enumerate(cols)]
            def fmt_row(r):
                return " | ".join(str(v if v is not None else "NULL").ljust(col_widths[i])
                                  for i, v in enumerate(r))
            header = fmt_row(cols)
            sep = "-+-".join("-" * w for w in col_widths)
            lines = [header, sep] + [fmt_row(r) for r in rows[:150]]
            if len(rows) > 150:
                lines.append(f"… {len(rows)} total rows, showing first 150")
            return "\n".join(lines)

        # ── UI queue poller ───────────────────────────────────────────
        def poll():
            try:
                while True:
                    item = ui_queue.get_nowait()
                    kind = item["type"]
                    if kind == "text":
                        append_text(item["text"], item.get("tag", "assistant"))
                    elif kind == "enable":
                        input_entry.configure(state="normal")
                        send_btn.configure(state="normal")
                        input_entry.focus()
            except q_module.Empty:
                pass
            try:
                self.root.after(40, poll)
            except Exception:
                pass

        self.root.after(40, poll)

        # ── Claude worker (background thread) ────────────────────────
        def call_claude(user_text):
            import anthropic

            api_key = api_key_var.get().strip()
            if not api_key:
                ui_queue.put({"type": "text",
                              "text": "Please enter your Anthropic API key above.\n\n",
                              "tag": "error"})
                ui_queue.put({"type": "enable"})
                return

            messages.append({"role": "user", "content": user_text})
            client = anthropic.Anthropic(api_key=api_key)

            tools = [{
                "name": "run_query",
                "description": (
                    "Run a read-only SQL SELECT query against the Terraforming Mars "
                    "game database and return the results as a formatted table."
                ),
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "sql": {"type": "string",
                                "description": "A SQL SELECT (or WITH…SELECT) query."}
                    },
                    "required": ["sql"]
                }
            }]

            try:
                while True:
                    collected_text = []
                    tool_uses = []      # list of {id, name, raw_input}
                    current_tool = None

                    with client.messages.stream(
                        model="claude-opus-4-7",
                        max_tokens=8000,
                        system=[{"type": "text", "text": SYSTEM_PROMPT,
                                 "cache_control": {"type": "ephemeral"}}],
                        tools=tools,
                        messages=messages,
                    ) as stream:
                        for event in stream:
                            if event.type == "content_block_start":
                                cb = event.content_block
                                if cb.type == "tool_use":
                                    current_tool = {"id": cb.id, "name": cb.name, "raw": ""}
                                    tool_uses.append(current_tool)
                                    ui_queue.put({"type": "text",
                                                  "text": f"\n[Querying database…]\n",
                                                  "tag": "tool"})
                            elif event.type == "content_block_delta":
                                d = event.delta
                                if d.type == "text_delta":
                                    collected_text.append(d.text)
                                    ui_queue.put({"type": "text", "text": d.text,
                                                  "tag": "assistant"})
                                elif d.type == "input_json_delta" and current_tool:
                                    current_tool["raw"] += d.partial_json
                            elif event.type == "content_block_stop":
                                current_tool = None

                        final_msg = stream.get_final_message()

                    messages.append({"role": "assistant", "content": final_msg.content})

                    if final_msg.stop_reason == "end_turn":
                        ui_queue.put({"type": "text", "text": "\n\n"})
                        break

                    if final_msg.stop_reason == "tool_use":
                        tool_results = []
                        for block in final_msg.content:
                            if block.type == "tool_use":
                                sql = block.input.get("sql", "")
                                # Show the SQL being run
                                preview = sql.strip()[:120].replace("\n", " ")
                                ui_queue.put({"type": "text",
                                              "text": f"  SQL: {preview}\n",
                                              "tag": "tool"})
                                result = run_query(sql)
                                tool_results.append({
                                    "type": "tool_result",
                                    "tool_use_id": block.id,
                                    "content": result
                                })
                        messages.append({"role": "user", "content": tool_results})
                        ui_queue.put({"type": "text", "text": "\n", "tag": "tool"})
                    else:
                        ui_queue.put({"type": "text", "text": "\n\n"})
                        break

            except Exception as exc:
                ui_queue.put({"type": "text", "text": f"\nError: {exc}\n\n", "tag": "error"})

            ui_queue.put({"type": "enable"})

        # ── Send handler ─────────────────────────────────────────────
        def on_send(event=None):
            user_text = input_var.get().strip()
            if not user_text:
                return
            input_var.set("")
            input_entry.configure(state="disabled")
            send_btn.configure(state="disabled")

            append_text("You: ", "label")
            append_text(user_text + "\n\n", "user")
            append_text("Claude: ", "label")

            threading.Thread(target=call_claude, args=(user_text,), daemon=True).start()

        send_btn.configure(command=on_send)
        input_entry.bind("<Return>", on_send)
        input_entry.focus()

        # Welcome
        append_text("Ask AI  —  Terraforming Mars Analyser\n", "label")
        append_text(
            "Ask me anything about your games: win rates, best corporations, "
            "player tendencies, card strategies, what the board looks like, "
            "and more. I can query the database directly to find answers.\n\n",
            "assistant"
        )

    def view_factor_result_scatter(self):

        self.clear_content()

        if not hasattr(self, "scatter_canvas"):
            self.scatter_canvas = None

        # -----------------------
        # Metric definitions
        # -----------------------

        METRICS = {

            "Terraform Rating": ("fs.terraform_rating", False),

            "Total Cards Played": ("pg.red_cards + pg.green_cards + pg.blue_cards", True),
            "Automated Cards Played": ("pg.green_cards", True),
            "Action/Effect Cards Played": ("pg.blue_cards", True),
            "Events Played": ("pg.red_cards", True),

            "Points from Cards": ("fs.cards_points", False),
            "Points from Greenery": ("fs.greenery_points", False),
            "Points from Cities": ("fs.cities_points", False),

            "Megacredit Production": ("fs.megacredits", False),
            "Steel Production": ("fs.steel", False),
            "Titanium Production": ("fs.titanium", False),
            "Plant Production": ("fs.plants", False),
            "Energy Production": ("fs.energy", False),
            "Heat Production": ("fs.heat", False),

            "Final Score": ("fs.final_points", False)
        }

        metric_names = list(METRICS.keys())

        # -----------------------
        # Dropdowns
        # -----------------------

        self.metric_var = tk.StringVar(value="Terraform Rating")
        self.result_var = tk.StringVar(value="Final Score")

        control_frame = tk.Frame(self.content_parent, bg="black")
        control_frame.pack(pady=20)

        ttk.Button(control_frame, text="Back", command=self.graphical_stats).grid(row=0, column=0)

        ttk.Label(control_frame, text="Factor").grid(row=0, column=1)
        ttk.Label(control_frame, text="Result").grid(row=0, column=2)

        ttk.Combobox(
            control_frame,
            textvariable=self.metric_var,
            values=metric_names,
            width=28,
            state="readonly"
        ).grid(row=1, column=1, padx=10)

        ttk.Combobox(
            control_frame,
            textvariable=self.result_var,
            values=metric_names,
            width=28,
            state="readonly"
        ).grid(row=1, column=2, padx=10)

        # -----------------------
        # Plot function
        # -----------------------

        def generate_plot():

            metric = self.metric_var.get()
            result = self.result_var.get()

            metric_sql, metric_needs_pg = METRICS[metric]
            result_sql, result_needs_pg = METRICS[result]

            needs_pg = metric_needs_pg or result_needs_pg

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            if needs_pg:

                query = f"""
                SELECT
                    {metric_sql},
                    {result_sql},
                    pgm.color,
                    fs.player_name,
                    fs.game_id,
                    fs.is_winner
                FROM final_scores fs

                JOIN players_games pgm
                ON pgm.game_id = fs.game_id
                AND pgm.name = fs.player_name

                JOIN players_generations pg
                ON fs.game_id = pg.game_id
                AND fs.player_name = pg.name

                WHERE pg.gen_num = (
                    SELECT MAX(gen_num)
                    FROM players_generations
                    WHERE game_id = pg.game_id
                    AND name = pg.name
                )
                """

            else:

                query = f"""
                SELECT
                    {metric_sql},
                    {result_sql},
                    pgm.color,
                    fs.player_name,
                    fs.game_id,
                    fs.is_winner
                FROM final_scores fs

                JOIN players_games pgm
                ON pgm.game_id = fs.game_id
                AND pgm.name = fs.player_name
                """

            cursor.execute(query)

            rows = cursor.fetchall()

            conn.close()

            if not rows:
                return

            x = []
            y = []
            colors = []
            labels = []

            color_map = {
                "red": "#d62728",
                "blue": "#1f77b4",
                "green": "#2ca02c",
                "yellow": "#ffdd00",
                "black": "#000000",
                "white": "#bbbbbb",
                "purple": "#9467bd",
                "orange": "#ff7f0e"
            }

            winner_flags = []

            for xv, yv, color, player, game, winner in rows:

                if xv is None or yv is None:
                    continue

                try:
                    xv = float(xv)
                    yv = float(yv)
                except:
                    continue

                x.append(xv)
                y.append(yv)

                winner_flags.append(winner == 1)

                c = color_map.get((color or "").lower(), "#888888")
                colors.append(c)

                labels.append(f"{player} (Game {game})\nX={xv}\nY={yv}")

            if len(x) < 2:
                return

            # Remove previous plot
            if self.scatter_canvas:
                self.scatter_canvas.get_tk_widget().destroy()

            fig, ax = plt.subplots(figsize=(8,5))

            # Convert to arrays
            x_arr = np.array(x)
            y_arr = np.array(y)
            colors_arr = np.array(colors)
            winner_flags = np.array(winner_flags)

            # Split winners / losers
            winner_idx = np.where(winner_flags)[0]
            loser_idx = np.where(~winner_flags)[0]

            # Non-winners
            scatter_loser = ax.scatter(
                x_arr[loser_idx],
                y_arr[loser_idx],
                c=colors_arr[loser_idx],
                s=80,
                alpha=0.85,
                edgecolors="black",
                linewidths=1
            )

            # Winners
            scatter_winner = ax.scatter(
                x_arr[winner_idx],
                y_arr[winner_idx],
                c=colors_arr[winner_idx],
                s=90,
                alpha=0.95,
                edgecolors="orange",
                linewidths=2.5
            )

            # -----------------------
            # Regression (all points)
            # -----------------------

            slope, intercept = np.polyfit(x_arr, y_arr, 1)

            x_sorted = np.linspace(x_arr.min(), x_arr.max(), 100)
            y_line = slope * x_sorted + intercept

            ax.plot(
                x_sorted,
                y_line,
                linestyle="--",
                color="black"
            )

            # -----------------------
            # R²
            # -----------------------

            y_pred = slope * x_arr + intercept

            ss_res = np.sum((y_arr - y_pred)**2)
            ss_tot = np.sum((y_arr - np.mean(y_arr))**2)

            r2 = 1 - ss_res/ss_tot

            ax.text(
                0.05,
                0.95,
                f"R² = {r2:.3f}",
                transform=ax.transAxes,
                bbox=dict(facecolor="white", alpha=0.8)
            )

            ax.set_xlabel(metric)
            ax.set_ylabel(result)

            # -----------------------
            # Hover tooltips
            # -----------------------

            annot = ax.annotate(
                "",
                xy=(0,0),
                xytext=(20,20),
                textcoords="offset points",
                bbox=dict(boxstyle="round", fc="w"),
                arrowprops=dict(arrowstyle="->")
            )

            annot.set_visible(False)

            def hover(event):

                if event.inaxes != ax:
                    return

                vis = annot.get_visible()

                cont1, ind1 = scatter_loser.contains(event)
                cont2, ind2 = scatter_winner.contains(event)

                if cont1:

                    idx = loser_idx[ind1["ind"][0]]

                elif cont2:

                    idx = winner_idx[ind2["ind"][0]]

                else:

                    if vis:
                        annot.set_visible(False)
                        fig.canvas.draw_idle()

                    return

                annot.xy = (x_arr[idx], y_arr[idx])
                annot.set_text(labels[idx])
                annot.set_visible(True)

                fig.canvas.draw_idle()

            fig.canvas.mpl_connect("motion_notify_event", hover)

            fig.tight_layout()

            self.scatter_canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
            self.scatter_canvas.draw()
            self.scatter_canvas.get_tk_widget().pack(pady=20)

        ttk.Button(
            control_frame,
            text="Generate Plot",
            command=generate_plot
        ).grid(row=1, column=3, padx=20)

    def open_selected_game(self, tree):
        # Get selected item
        selected = tree.selection()
        if not selected:
            return

        item = tree.item(selected[0])
        values = item["values"]
        
        if not values:
            return

        game_number = values[0]  # assuming first column is game_number

        # Call view_single_game which will handle background, player table, and buttons
        self.view_single_game(game_number)

    def show_colony_visits_window(self, game_number):
        window = tk.Toplevel(self.root)
        window.title(f"Colony Visits – Game {game_number}")
        window.geometry("900x600")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT selected_colonies_list
            FROM games
            WHERE game_number = ?
        """, (game_number,))
        
        result = cursor.fetchone()
        if not result or not result[0]:
            tk.Label(window, text="No colonies selected for this game.").pack()
            return

        active_colonies = [c.strip() for c in result[0].split(",")]

        cursor.execute("""
            SELECT gen_number, colonies_visited
            FROM generations
            WHERE game_number = ?
            ORDER BY gen_number
        """, (game_number,))
        
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(window, text="No generation data found.").pack()
            return

        generations = []
        cumulative_counts = {colony: [] for colony in active_colonies}
        running_totals = {colony: 0 for colony in active_colonies}

        for gen_number, visited in rows:
            generations.append(gen_number)

            visited_list = [v.strip() for v in visited.split(",")] if visited else []

            for colony in visited_list:
                if colony in running_totals:
                    running_totals[colony] += 1

            for colony in active_colonies:
                cumulative_counts[colony].append(running_totals[colony])


        colony_colors = {
            "Callisto": "#DB29FE",
            "Ceres": "#7E6138",
            "Enceladus": "#A7FF33",
            "Europa": "#00B2CA",
            "Ganymede": "#1FB61C",
            "Io": "#C63F00",
            "Luna": "#68999C",
            "Miranda": "#055A05",
            "Pluto": "#B41F69",
            "Titan": "#FFDD00",
            "Triton": "#454545",
        }

        # --- Create Matplotlib Figure ---
        fig = Figure(figsize=(8, 5), dpi=100)
        ax = fig.add_subplot(111)

        offset_spacing = 0.05

        for i, colony in enumerate(active_colonies):
            color = colony_colors.get(colony, "#000000")
            offset = i * offset_spacing
            adjusted_counts = [v + offset for v in cumulative_counts[colony]]

            ax.plot(
                generations,
                adjusted_counts,
                label=colony,
                color=color,
                linewidth=2
            )
            ax.scatter(
                generations,
                adjusted_counts,
                color=color
            )

        ax.set_xlabel("Generation")
        ax.set_ylabel("Cumulative Visits")
        ax.set_title(f"Colony Visits Over Generations (Game {game_number})")
        ax.legend()
        ax.grid(True)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # Game-records helpers
    # ------------------------------------------------------------------

    def _collect_resource_data(self, cursor):
        """Aggregate non-standard resources from cards, corps, and preludes.

        Returns:
            res_pg        : {(player, game_number): {res_type: total_count}}
            sources_pg    : {(player, game_number): [source_name, ...]}
            best_single   : {"count","player","game","source","type"} | None
        """
        from collections import defaultdict

        res_pg     = defaultdict(lambda: defaultdict(int))
        sources_pg = defaultdict(list)
        best_single = None

        def _si(x):
            try: return int(x)
            except: return 0

        def _upd(count, player, gn, source, rt):
            nonlocal best_single
            if count > 0 and (best_single is None or count > best_single["count"]):
                best_single = {"count": count, "player": player,
                               "game": gn, "source": source, "type": rt}

        # ── Cards (non-Prelude type) ──────────────────────────────────
        cursor.execute("""
            SELECT pc.game_number, pc.player, pc.card, pc.resources, c.resource
            FROM players_cards pc
            JOIN cards c ON pc.card = c.name
            WHERE c.resource IS NOT NULL AND c.resource != ''
              AND (pc.type IS NULL OR pc.type != 'Prelude')
        """)
        for gn, player, card, res_count, res_type in cursor.fetchall():
            rt    = res_type.strip().lower()
            count = _si(res_count)
            if count > 0:
                res_pg[(player, gn)][rt] += count
                sources_pg[(player, gn)].append(card)
                _upd(count, player, gn, card, rt)

        # ── Board-of-Directors preludes (players_cards, type='Prelude') ─
        cursor.execute("""
            SELECT pc.game_number, pc.player, pc.card, pc.resources, p.prelude_resource
            FROM players_cards pc
            JOIN preludes p ON pc.card = p.name
            WHERE pc.type = 'Prelude'
              AND p.prelude_resource IS NOT NULL AND p.prelude_resource != ''
        """)
        for gn, player, prelude, res_count, res_type in cursor.fetchall():
            rt    = res_type.strip().lower()
            count = _si(res_count)
            if count > 0:
                res_pg[(player, gn)][rt] += count
                sources_pg[(player, gn)].append(prelude)
                _upd(count, player, gn, prelude, rt)

        # ── Regular preludes (prelude_resources text) ────────────────────
        # Supports two label formats written by data entry:
        #   "Prelude 1:10"            — slot label (new format)
        #   "Main Belt Asteroids:20"  — card name as label (old/manual format)
        # BoD preludes stored in players_cards are preloaded to avoid
        # double-counting when a card-name label matches one.
        cursor.execute(
            "SELECT game_number, player, card FROM players_cards WHERE type='Prelude'")
        bod_prelude_set = {(gn, p, c) for gn, p, c in cursor.fetchall()}

        cursor.execute(
            "SELECT name, prelude_resource FROM preludes "
            "WHERE prelude_resource IS NOT NULL AND prelude_resource != ''")
        prelude_res_map = {n: rt for n, rt in cursor.fetchall()}

        cursor.execute("""
            SELECT g.game_number, fs.player_name,
                   pg.prelude1, pg.prelude2, pg.prelude3,
                   fs.prelude_resources
            FROM final_scores fs
            JOIN games g ON fs.game_id = g.game_id
            JOIN players_games pg
                ON pg.game_id = g.game_id AND pg.name = fs.player_name
            WHERE fs.prelude_resources IS NOT NULL
              AND TRIM(CAST(fs.prelude_resources AS TEXT)) NOT IN ('', '0')
        """)
        for gn, player, p1, p2, p3, pr_str in cursor.fetchall():
            slot_map = {}
            if p1: slot_map["Prelude 1"] = p1
            if p2: slot_map["Prelude 2"] = p2
            if p3:
                for idx, ex in enumerate(
                        [x.strip() for x in str(p3).split(",") if x.strip()], start=3):
                    slot_map[f"Prelude {idx}"] = ex

            for part in str(pr_str).split(";"):
                part = part.strip()
                if not part or ":" not in part:
                    continue
                label, count_str = part.rsplit(":", 1)
                label = label.strip()
                count = _si(count_str.strip())
                if count <= 0:
                    continue

                if label.startswith("Prelude "):
                    # Slot-based label → look up the actual prelude card name
                    prelude_name = slot_map.get(label)
                    if not prelude_name:
                        continue
                else:
                    # Card-name label → the label itself is the prelude name
                    prelude_name = label
                    # Skip if already tracked in players_cards (BoD prelude)
                    # to avoid double-counting
                    if (gn, player, prelude_name) in bod_prelude_set:
                        continue

                rt = prelude_res_map.get(prelude_name, "").strip().lower()
                if not rt:
                    continue
                res_pg[(player, gn)][rt] += count
                sources_pg[(player, gn)].append(prelude_name)
                _upd(count, player, gn, prelude_name, rt)

        # ── Corp resources (final_scores.corp_resources) ──────────────
        cursor.execute("""
            SELECT g.game_number, fs.player_name,
                   pg.corporation, c.corp_resource, fs.corp_resources
            FROM final_scores fs
            JOIN games g ON fs.game_id = g.game_id
            JOIN players_games pg
                ON pg.game_id = g.game_id AND pg.name = fs.player_name
            JOIN corporations c ON pg.corporation = c.name
            WHERE c.corp_resource IS NOT NULL AND c.corp_resource != ''
              AND fs.corp_resources IS NOT NULL
              AND TRIM(CAST(fs.corp_resources AS TEXT)) NOT IN ('', '0')
        """)
        for gn, player, corp_name, corp_res_type, corp_res_count in cursor.fetchall():
            rt    = corp_res_type.strip().lower()
            count = _si(corp_res_count)
            if count > 0:
                res_pg[(player, gn)][rt] += count
                sources_pg[(player, gn)].append(corp_name)
                _upd(count, player, gn, corp_name, rt)

        return res_pg, sources_pg, best_single

    def _count_records_per_player(self):
        """Return {player_name: count} of unique all-time records held (one pass)."""
        from collections import defaultdict
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        counts = defaultdict(int)

        def _best_holders(query, params, agg, col=None):
            """Find distinct players who achieved the global best for a numeric column."""
            cursor.execute(query, params)
            rows = cursor.fetchall()
            if not rows:
                return []
            best = (max if agg == "MAX" else min)(r[-1] for r in rows if r[-1] is not None)
            seen = set()
            result = []
            for row in rows:
                p, val = row[0], row[-1]
                if val == best and p not in seen:
                    result.append(p); seen.add(p)
            return result

        # ── Score columns ───────────────────────────────────────────────
        for col, agg in [
            ("final_points","MAX"),("terraform_rating","MAX"),("cards_points","MAX"),
            ("greenery_points","MAX"),("cities_points","MAX"),("megacredits","MAX"),
            ("steel","MAX"),("titanium","MAX"),("plants","MAX"),("energy","MAX"),("heat","MAX"),
            ("final_points","MIN"),("terraform_rating","MIN"),("cards_points","MIN"),
            ("greenery_points","MIN"),("cities_points","MIN"),
        ]:
            cursor.execute(f"SELECT {agg}(CAST({col} AS INTEGER)) FROM final_scores WHERE {col} IS NOT NULL AND TRIM(CAST({col} AS TEXT))!=''")
            best = cursor.fetchone()[0]
            if best is None: continue
            cursor.execute(f"SELECT DISTINCT player_name FROM final_scores WHERE CAST({col} AS INTEGER)=?", (best,))
            for (p,) in cursor.fetchall():
                counts[p] += 1

        # ── Milestones & Awards funded ──────────────────────────────────
        cursor.execute("SELECT funded_by, COUNT(*) FROM funded_milestones WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        ms_all = cursor.fetchall()
        if ms_all:
            best = max(c for _, c in ms_all)
            for p, c in ms_all:
                if c == best: counts[p] += 1; break  # first holder only

        cursor.execute("SELECT funded_by, COUNT(*) FROM funded_awards WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        aw_all = cursor.fetchall()
        if aw_all:
            best = max(c for _, c in aw_all)
            seen = set()
            for p, c in aw_all:
                if c == best and p not in seen: counts[p] += 1; seen.add(p)

        # Awards points, M+A, Colonies
        cursor.execute("SELECT player_name, game_id, awards, second_place_awards FROM final_scores")
        aw_pts = {}
        for p, gid, awds, sec in cursor.fetchall():
            a = len([x for x in (awds or "").split(",") if x.strip()])
            s = len([x for x in (sec or "").split(",") if x.strip()])
            aw_pts[(p, gid)] = a * 5 + s * 2
        if aw_pts:
            best = max(aw_pts.values())
            seen = set()
            for (p, gid), pts in aw_pts.items():
                if pts == best and p not in seen: counts[p] += 1; seen.add(p)

        cursor.execute("SELECT player_name, game_id, colonies FROM final_scores WHERE colonies IS NOT NULL AND TRIM(colonies)!=''")
        col_totals = {}
        for p, gid, col_str in cursor.fetchall():
            try: col_totals[(p, gid)] = sum(int(x.split(":")[1]) for x in col_str.split(",") if ":" in x)
            except: pass
        if col_totals:
            best = max(col_totals.values())
            seen = set()
            for (p, gid), total in col_totals.items():
                if total == best and p not in seen: counts[p] += 1; seen.add(p)

        # ── Card play ───────────────────────────────────────────────────
        cursor.execute("SELECT game_id, name, MAX(gen_num), green_cards, blue_cards, red_cards FROM players_generations GROUP BY game_id, name")
        card_data = {}
        for gid, p, _, green, blue, red in cursor.fetchall():
            green = green or 0; blue = blue or 0; red = red or 0
            total = green + blue + red
            if total > 0: card_data[(p, gid)] = (total, green, blue, red)
        cursor.execute("SELECT player_name, game_id, cards_points FROM final_scores WHERE cards_points IS NOT NULL AND TRIM(CAST(cards_points AS TEXT))!=''")
        cpts = {(p, gid): int(pts) for p, gid, pts in cursor.fetchall()}
        if card_data:
            for idx in range(4):  # total, green, blue, red
                best = max(v[idx] for v in card_data.values())
                seen = set()
                for (p, gid), vals in card_data.items():
                    if vals[idx] == best and p not in seen: counts[p] += 1; seen.add(p)
            avg_pts = {k: cpts[k] / v[0] for k, v in card_data.items() if k in cpts and v[0] > 0}
            if avg_pts:
                best = max(avg_pts.values())
                seen = set()
                for (p, gid), avg in avg_pts.items():
                    if avg == best and p not in seen: counts[p] += 1; seen.add(p)

        # ── Tags ────────────────────────────────────────────────────────
        TAG_NAMES = ["building","space","city","power","plant","microbe","animal","science","earth","jovian","venus","wild"]
        cursor.execute("SELECT name, tags FROM corporations"); corp_tmap = {n: t for n, t in cursor.fetchall()}
        cursor.execute("SELECT name, tags FROM preludes"); pre_tmap = {n: t for n, t in cursor.fetchall()}
        def _ptags(s): return [t.strip().lower() for t in s.split(",")] if s else []
        def _is_tag(v):
            try: return v is not None and int(v) > 0
            except: return False
        cursor.execute("SELECT pg.game_id, pg.name, pg.corporation, pg.prelude1, pg.prelude2, pg.prelude3, pg.additional_corp FROM players_games pg")
        tag_counts = defaultdict(lambda: {t: 0 for t in TAG_NAMES})
        for gid, p, corp, p1, p2, p3, add_corp in cursor.fetchall():
            k = (p, gid)
            all_corps = [corp] + ([c.strip() for c in add_corp.split(",") if c.strip()] if add_corp else [])
            for c in all_corps:
                for tag in _ptags(corp_tmap.get(c, "")):
                    if tag in TAG_NAMES: tag_counts[k][tag] += 1
            all_pre = ([p1] if p1 else []) + ([p2] if p2 else []) + ([x.strip() for x in p3.split(",") if x.strip()] if p3 else [])
            for pre in all_pre:
                for tag in _ptags(pre_tmap.get(pre, "")):
                    if tag in TAG_NAMES: tag_counts[k][tag] += 1
        cursor.execute("SELECT pc.player, g.game_id, c.building, c.space, c.city, c.power, c.plant, c.microbe, c.animal, c.science, c.earth, c.jovian, c.venus, c.wild FROM players_cards pc JOIN cards c ON pc.card=c.name JOIN games g ON pc.game_number=g.game_number")
        for row in cursor.fetchall():
            p, gid = row[0], row[1]; k = (p, gid)
            for tag, val in zip(TAG_NAMES, row[2:]):
                if _is_tag(val): tag_counts[k][tag] += 1
        for tag in TAG_NAMES:
            best = max((tc[tag] for tc in tag_counts.values()), default=0)
            if best == 0: continue
            seen = set()
            for (p, gid), tc in tag_counts.items():
                if tc[tag] == best and p not in seen: counts[p] += 1; seen.add(p)

        # ── Resources (cards + corps + preludes) ────────────────────────
        res_pg, _, _ = self._collect_resource_data(cursor)
        total_res = {k: sum(v.values()) for k, v in res_pg.items()}
        if total_res:
            best = max(total_res.values())
            seen = set()
            for (p, gn), total in total_res.items():
                if total == best and p not in seen: counts[p] += 1; seen.add(p)
        for rt in {rt for v in res_pg.values() for rt in v}:
            best = max(v.get(rt, 0) for v in res_pg.values())
            if best == 0: continue
            seen = set()
            for (p, gn), rc in res_pg.items():
                if rc.get(rt, 0) == best and p not in seen: counts[p] += 1; seen.add(p)

        # ── Win streak ───────────────────────────────────────────────────
        cursor.execute("SELECT pg.name, g.game_number, g.winner FROM players_games pg JOIN games g ON pg.game_id=g.game_id ORDER BY pg.name, g.game_number")
        phist = defaultdict(list)
        for name, gn, winner in cursor.fetchall():
            phist[name].append(winner == name)
        streaks = {}
        for p, hist in phist.items():
            cur = best = 0
            for won in hist:
                if won: cur += 1; best = max(best, cur)
                else: cur = 0
            if best > 0: streaks[p] = best
        if streaks:
            best = max(streaks.values())
            seen = set()
            for p, s in streaks.items():
                if s == best and p not in seen: counts[p] += 1; seen.add(p)

        # ── Board records ────────────────────────────────────────────────
        SPACE_CITY_CARDS = ['Ganymede Colony','Phobos Space Haven','Luna Metropolis','Dawn City','Maxwell Base','Stratopolis','Stanford Torus']
        sc_ph = ','.join('?' * len(SPACE_CITY_CARDS))
        HEX_NEIGHBORS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]
        cursor.execute(f"SELECT game_number, player, COUNT(*) FROM players_cards WHERE card IN ({sc_ph}) GROUP BY game_number, player", SPACE_CITY_CARDS)
        sc_all = {(gn, p): c for gn, p, c in cursor.fetchall()}
        cursor.execute("SELECT game_number, q, r, tile_type, owner FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!=''")
        pg_tiles = defaultdict(list); pg_set = defaultdict(set)
        for gn, q, r, tt, owner in cursor.fetchall():
            pg_tiles[(owner, gn)].append((q, r, tt)); pg_set[(owner, gn)].add((q, r))
        board_data = {}
        for (owner, gn), tlist in pg_tiles.items():
            coords = [(q, r) for q, r, _ in tlist]; tset = pg_set[(owner, gn)]
            cursor.execute("SELECT q,r FROM tiles WHERE game_number=? AND tile_type='Greenery'", (gn,))
            greens_gn = set(cursor.fetchall())
            visited = set(); largest = 0
            for coord in coords:
                if coord in visited: continue
                queue = [coord]; visited.add(coord); size = 0
                while queue:
                    cq, cr = queue.pop(); size += 1
                    for dq, dr in HEX_NEIGHBORS:
                        nb = (cq + dq, cr + dr)
                        if nb in tset and nb not in visited: visited.add(nb); queue.append(nb)
                largest = max(largest, size)
            isolated = sum(1 for cq, cr in coords if not any((cq+dq, cr+dr) in tset for dq, dr in HEX_NEIGHBORS))
            city_coords = [(q, r) for q, r, t in tlist if t in ('City', 'Capital')]
            avg_adj = (sum(1 for cq, cr in city_coords for dq, dr in HEX_NEIGHBORS if (cq+dq, cr+dr) in greens_gn) / len(city_coords)) if city_coords else None
            board_data[(owner, gn)] = {
                'tiles': len(tlist), 'greeneries': sum(1 for _, _, t in tlist if t == 'Greenery'),
                'cities': len(city_coords) + sc_all.get((gn, owner), 0),
                'specials': sum(1 for _, _, t in tlist if t == 'Special'),
                'sc': sc_all.get((gn, owner), 0), 'consec': largest,
                'isolated': isolated, 'avg_adj': avg_adj,
            }
        if board_data:
            for key in ['tiles', 'greeneries', 'cities', 'specials', 'sc', 'consec', 'isolated']:
                best = max((v[key] for v in board_data.values()), default=0)
                if best == 0: continue
                seen = set()
                for (p, gn), vals in board_data.items():
                    if vals[key] == best and p not in seen: counts[p] += 1; seen.add(p)
            aav = [(p, v['avg_adj']) for (p, gn), v in board_data.items() if v['avg_adj'] is not None]
            if aav:
                best = max(v for _, v in aav)
                seen = set()
                for p, v in aav:
                    if abs(v - best) < 0.01 and p not in seen: counts[p] += 1; seen.add(p)

        # ── Turmoil records ────────────────────────────────────────
        cursor.execute("""
            SELECT chairman, game_id, COUNT(*) AS cnt FROM generations
            WHERE chairman IS NOT NULL AND chairman != '' AND chairman NOT IN ('None','Neutral')
            GROUP BY game_id, chairman
        """)
        _cr = cursor.fetchall()
        if _cr:
            _best = max(c for _, _, c in _cr)
            _seen = set()
            for p, _, c in _cr:
                if c == _best and p not in _seen: counts[p] += 1; _seen.add(p)

        cursor.execute("""
            SELECT game_id, gen_number, party_leaders FROM generations
            WHERE party_leaders IS NOT NULL AND party_leaders != ''
        """)
        _ldr_sg = defaultdict(lambda: defaultdict(int))
        _ldr_gen = []
        for _gid, _, _ls in cursor.fetchall():
            _gc = defaultdict(int)
            for _pt in _ls.split(","):
                if ":" in _pt:
                    _, _l = _pt.split(":", 1)
                    if _l and _l not in ("None", "Neutral", ""):
                        _ldr_sg[_gid][_l] += 1; _gc[_l] += 1
            for _p, _c in _gc.items(): _ldr_gen.append((_c, _p))
        _ldr_sg_flat = [(c, p) for _d in _ldr_sg.values() for p, c in _d.items()]
        for _data in (_ldr_sg_flat, _ldr_gen):
            if _data:
                _best = max(c for c, _ in _data); _seen = set()
                for c, p in _data:
                    if c == _best and p not in _seen: counts[p] += 1; _seen.add(p)

        cursor.execute("""
            SELECT name, game_id, delegates FROM players_generations
            WHERE delegates IS NOT NULL AND delegates != ''
        """)
        _del_sg = defaultdict(lambda: defaultdict(int))
        _del_gen = []; _dpty_sg = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
        _dpty_gen = []
        for _nm, _gid, _dstr in cursor.fetchall():
            _gt = 0
            for _pt in _dstr.split(","):
                if ":" in _pt:
                    _pty, _cs = _pt.split(":", 1)
                    try:
                        _cv = int(_cs); _gt += _cv
                        _dpty_sg[_gid][_nm][_pty] += _cv; _dpty_gen.append((_cv, _nm))
                    except: pass
            if _gt: _del_sg[_gid][_nm] += _gt; _del_gen.append((_gt, _nm))
        _del_sg_flat  = [(c, p) for _d in _del_sg.values() for p, c in _d.items()]
        _dpty_sg_flat = [(c, p) for _d in _dpty_sg.values()
                         for _pd in _d.values() for c in _pd.values()
                         for p in [list(_d.keys())[list(_d.values()).index(_pd)]]]
        # simpler approach
        _dpty_sg_flat = []
        for _gid, _pd in _dpty_sg.items():
            for _p, _parties in _pd.items():
                for _, _c in _parties.items():
                    _dpty_sg_flat.append((_c, _p))
        for _data in (_del_sg_flat, _del_gen, _dpty_sg_flat, _dpty_gen):
            if _data:
                _best = max(c for c, _ in _data); _seen = set()
                for c, p in _data:
                    if c == _best and p not in _seen: counts[p] += 1; _seen.add(p)

        conn.close()
        return dict(counts)

    def _get_game_records(self, game_number):
        """Return a list of record strings held by game_number (all record categories)."""
        from collections import defaultdict

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        records = []

        cursor.execute("SELECT game_id, final_generation, duration_minutes FROM games WHERE game_number=?", (game_number,))
        row = cursor.fetchone()
        if not row:
            conn.close(); return []
        game_id, this_gen, this_dur = row

        # ── Score-column helper ───────────────────────────────────────
        def pscore(label, col, agg="MAX"):
            cursor.execute(f"SELECT {agg}(CAST({col} AS INTEGER)) FROM final_scores WHERE {col} IS NOT NULL AND TRIM(CAST({col} AS TEXT))!=''")
            best = cursor.fetchone()[0]
            if best is None: return
            cursor.execute(f"SELECT player_name FROM final_scores WHERE game_id=? AND CAST({col} AS INTEGER)=?", (game_id, best))
            for (name,) in cursor.fetchall():
                records.append(f"{label} – {name} ({best})")

        # ── Player Records ────────────────────────────────────────────
        for lbl, col, agg in [
            ("Highest Final Score",          "final_points",    "MAX"),
            ("Highest TR",                   "terraform_rating","MAX"),
            ("Highest Card Points",          "cards_points",    "MAX"),
            ("Highest Greenery Points",      "greenery_points", "MAX"),
            ("Highest City Points",          "cities_points",   "MAX"),
            ("Highest MC Production",        "megacredits",     "MAX"),
            ("Highest Steel Production",     "steel",           "MAX"),
            ("Highest Titanium Production",  "titanium",        "MAX"),
            ("Highest Plant Production",     "plants",          "MAX"),
            ("Highest Energy Production",    "energy",          "MAX"),
            ("Highest Heat Production",      "heat",            "MAX"),
        ]:
            pscore(lbl, col, agg)

        # Milestones & Awards funded per player
        cursor.execute("SELECT funded_by, game_id, COUNT(*) FROM funded_milestones WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        ms_all = [(p, gid, c) for p, gid, c in cursor.fetchall()]
        ms_map = {(p, gid): c for p, gid, c in ms_all}
        if ms_all:
            best = max(c for _, _, c in ms_all)
            for p, gid, c in ms_all:
                if gid == game_id and c == best:
                    records.append(f"Most Milestones Funded – {p} ({c})")

        cursor.execute("SELECT funded_by, game_id, COUNT(*) FROM funded_awards WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        aw_all = [(p, gid, c) for p, gid, c in cursor.fetchall()]
        if aw_all:
            best = max(c for _, _, c in aw_all)
            for p, gid, c in aw_all:
                if gid == game_id and c == best:
                    records.append(f"Most Awards Funded – {p} ({c})")

        # Awards Points & M+A Points
        cursor.execute("SELECT player_name, game_id, awards, second_place_awards FROM final_scores")
        aw_pts = {}
        for p, gid, awds, sec in cursor.fetchall():
            a = len([x for x in (awds or "").split(",") if x.strip()])
            s = len([x for x in (sec or "").split(",") if x.strip()])
            aw_pts[(p, gid)] = a * 5 + s * 2
        if aw_pts:
            best = max(aw_pts.values())
            for (p, gid), pts in aw_pts.items():
                if gid == game_id and pts == best:
                    records.append(f"Most Awards Points – {p} ({pts})")
        ms_pts = {(p, gid): c * 5 for p, gid, c in ms_all}
        combined = {k: ms_pts.get(k, 0) + aw_pts.get(k, 0) for k in set(ms_pts) | set(aw_pts)}
        if combined:
            best = max(combined.values())
            for (p, gid), pts in combined.items():
                if gid == game_id and pts == best:
                    records.append(f"Most M+A Points – {p} ({pts})")

        # Colonies built
        cursor.execute("SELECT player_name, game_id, colonies FROM final_scores WHERE colonies IS NOT NULL AND TRIM(colonies)!=''")
        col_totals = {}
        for p, gid, col_str in cursor.fetchall():
            try: col_totals[(p, gid)] = sum(int(x.split(":")[1]) for x in col_str.split(",") if ":" in x)
            except: pass
        if col_totals:
            best = max(col_totals.values())
            for (p, gid), total in col_totals.items():
                if gid == game_id and total == best:
                    records.append(f"Most Colonies Built – {p} ({total})")

        # ── Worst Performances ────────────────────────────────────────
        for lbl, col in [
            ("Lowest Final Score",     "final_points"),
            ("Lowest TR",              "terraform_rating"),
            ("Lowest Card Points",     "cards_points"),
            ("Lowest Greenery Points", "greenery_points"),
            ("Lowest City Points",     "cities_points"),
        ]:
            pscore(lbl, col, "MIN")

        # Lowest winning score
        cursor.execute("SELECT player_name, game_id, CAST(final_points AS INTEGER) FROM final_scores WHERE is_winner=1 AND final_points IS NOT NULL AND TRIM(CAST(final_points AS TEXT))!=''")
        ws = cursor.fetchall()
        if ws:
            best = min(r[2] for r in ws)
            for p, gid, pts in ws:
                if gid == game_id and pts == best:
                    records.append(f"Lowest Winning Score – {p} ({pts})")

        # ── Game / Duration ───────────────────────────────────────────
        if this_gen:
            cursor.execute("SELECT MAX(final_generation) FROM games")
            if cursor.fetchone()[0] == this_gen: records.append(f"Most Generations ({this_gen})")
            cursor.execute("SELECT MIN(final_generation) FROM games WHERE final_generation>0")
            if cursor.fetchone()[0] == this_gen: records.append(f"Fewest Generations ({this_gen})")

        for param_col, label in [("temp_maxxed","Temperature"),("oxygen_maxxed","Oxygen"),("oceans_maxxed","Oceans")]:
            cursor.execute(f"SELECT game_number, MIN(gen_number) FROM generations WHERE {param_col}=1 GROUP BY game_number")
            fd = dict(cursor.fetchall())
            if not fd: continue
            val = fd.get(game_number)
            if val is None: continue
            if val == min(fd.values()): records.append(f"Fewest Gens to Max {label} ({val})")
            if val == max(fd.values()): records.append(f"Most Gens to Max {label} ({val})")

        if this_dur:
            cursor.execute("SELECT MAX(duration_minutes) FROM games WHERE duration_minutes>0")
            if cursor.fetchone()[0] == this_dur: records.append(f"Longest Game ({this_dur} min)")
            cursor.execute("SELECT MIN(duration_minutes) FROM games WHERE duration_minutes>0")
            if cursor.fetchone()[0] == this_dur: records.append(f"Shortest Game ({this_dur} min)")

        # ── Single-generation jumps ───────────────────────────────────
        cursor.execute("SELECT game_number, gen_number, temp, oxygen, oceans FROM generations ORDER BY game_number, gen_number")
        ggens = defaultdict(list)
        for gn, gen, t, o, c in cursor.fetchall():
            ggens[gn].append((gen, t, o, c))
        all_jumps = []
        for gn, gens in ggens.items():
            for i in range(1, len(gens)):
                dt = max(0, gens[i][1] - gens[i-1][1])
                do = max(0, gens[i][2] - gens[i-1][2])
                dc = max(0, gens[i][3] - gens[i-1][3])
                all_jumps.append((dt // 2 + do + dc, dt, do, dc, gn, gens[i][0]))
        if all_jumps:
            for lbl, idx in [("Largest Total Terraform Steps",0),("Largest Temp Jump",1),("Largest Oxygen Jump",2),("Largest Ocean Jump",3)]:
                best = max(j[idx] for j in all_jumps)
                seen = set()
                for j in all_jumps:
                    if j[4] == game_number and j[idx] == best and j[4] not in seen:
                        records.append(f"{lbl} ({j[idx]} in gen {j[5]})"); seen.add(j[4])

        # ── Card Play Records ─────────────────────────────────────────
        cursor.execute("""
            SELECT pg.game_id, pg.name, MAX(pg.gen_num), pg.green_cards, pg.blue_cards, pg.red_cards
            FROM players_generations pg GROUP BY pg.game_id, pg.name
        """)
        card_data = {}
        for gid, player, _, green, blue, red in cursor.fetchall():
            green = green or 0; blue = blue or 0; red = red or 0
            total = green + blue + red
            if total > 0: card_data[(player, gid)] = (total, green, blue, red)
        cursor.execute("SELECT player_name, game_id, cards_points FROM final_scores WHERE cards_points IS NOT NULL AND TRIM(CAST(cards_points AS TEXT))!=''")
        cpts = {(p, gid): int(pts) for p, gid, pts in cursor.fetchall()}
        if card_data:
            for lbl, idx in [("Most Total Cards",0),("Most Automated Cards",1),("Most Action Cards",2),("Most Event Cards",3)]:
                best = max(v[idx] for v in card_data.values())
                for (p, gid), vals in card_data.items():
                    if gid == game_id and vals[idx] == best:
                        records.append(f"{lbl} – {p} ({best})")
            avg_pts = {k: cpts[k] / v[0] for k, v in card_data.items() if k in cpts and v[0] > 0}
            if avg_pts:
                best = max(avg_pts.values())
                for (p, gid), avg in avg_pts.items():
                    if gid == game_id and avg == best:
                        records.append(f"Best Avg Points/Card – {p} ({round(avg, 2)})")

        # Cards in single generation
        cursor.execute("SELECT game_id, name, gen_num, green_cards, blue_cards, red_cards FROM players_generations ORDER BY game_id, name, gen_num")
        prev_state = {}; gen_card_bests = []
        for gid, player, gen, green, blue, red in cursor.fetchall():
            green = green or 0; blue = blue or 0; red = red or 0
            k = (player, gid)
            if k in prev_state:
                pg, pb, pr = prev_state[k]
                gen_card_bests.append((max(0,green-pg)+max(0,blue-pb)+max(0,red-pr), gid, player, gen))
            prev_state[k] = (green, blue, red)
        if gen_card_bests:
            best = max(r[0] for r in gen_card_bests)
            seen = set()
            for total, gid, player, gen in gen_card_bests:
                if gid == game_id and total == best and gid not in seen:
                    records.append(f"Most Cards in One Gen – {player} ({total} in gen {gen})"); seen.add(gid)

        # ── Tag Records ───────────────────────────────────────────────
        TAG_NAMES = ["building","space","city","power","plant","microbe","animal","science","earth","jovian","venus","wild"]
        cursor.execute("SELECT name, tags FROM corporations")
        corp_tmap = {n: t for n, t in cursor.fetchall()}
        cursor.execute("SELECT name, tags FROM preludes")
        pre_tmap = {n: t for n, t in cursor.fetchall()}
        def parse_tags(s): return [t.strip().lower() for t in s.split(",")] if s else []
        def is_tag(v):
            try: return v is not None and int(v) > 0
            except: return False
        cursor.execute("SELECT pg.game_id, pg.name, pg.corporation, pg.prelude1, pg.prelude2, pg.prelude3, pg.additional_corp FROM players_games pg")
        tag_counts = defaultdict(lambda: {t: 0 for t in TAG_NAMES})
        for gid, player, corp, p1, p2, p3, add_corp in cursor.fetchall():
            k = (player, gid)
            all_corps = [corp] + ([c.strip() for c in add_corp.split(",") if c.strip()] if add_corp else [])
            for c in all_corps:
                for tag in parse_tags(corp_tmap.get(c, "")):
                    if tag in TAG_NAMES: tag_counts[k][tag] += 1
            all_pre = ([p1] if p1 else []) + ([p2] if p2 else []) + ([x.strip() for x in p3.split(",") if x.strip()] if p3 else [])
            for pre in all_pre:
                for tag in parse_tags(pre_tmap.get(pre, "")):
                    if tag in TAG_NAMES: tag_counts[k][tag] += 1
        cursor.execute("SELECT pc.player, g.game_id, c.building, c.space, c.city, c.power, c.plant, c.microbe, c.animal, c.science, c.earth, c.jovian, c.venus, c.wild FROM players_cards pc JOIN cards c ON pc.card=c.name JOIN games g ON pc.game_number=g.game_number")
        for row in cursor.fetchall():
            p, gid = row[0], row[1]; k = (p, gid)
            for tag, val in zip(TAG_NAMES, row[2:]):
                if is_tag(val): tag_counts[k][tag] += 1
        for tag in TAG_NAMES:
            best = max((counts[tag] for counts in tag_counts.values()), default=0)
            if best == 0: continue
            for (p, gid), counts in tag_counts.items():
                if gid == game_id and counts[tag] == best:
                    records.append(f"Most {tag.capitalize()} Tags – {p} ({best})")

        # ── Non-Standard Resource Records (cards + corps + preludes) ─────
        res_totals, _, _ = self._collect_resource_data(cursor)
        total_res = {k: sum(v.values()) for k, v in res_totals.items()}
        if total_res:
            best = max(total_res.values())
            for (p, gn), total in total_res.items():
                if gn == game_number and total == best:
                    records.append(f"Most Total Resources – {p} ({total})")
        for rt in sorted({rt for v in res_totals.values() for rt in v}):
            best = max(v.get(rt, 0) for v in res_totals.values())
            if best == 0: continue
            for (p, gn), counts in res_totals.items():
                if gn == game_number and counts.get(rt, 0) == best:
                    records.append(f"Most {rt.capitalize()} Resources – {p} ({best})")

        # ── Average score & win margin ────────────────────────────────
        cursor.execute("SELECT game_id, CAST(final_points AS INTEGER) FROM final_scores WHERE final_points IS NOT NULL AND TRIM(CAST(final_points AS TEXT))!=''")
        sbg = defaultdict(list)
        for gid, pts in cursor.fetchall(): sbg[gid].append(pts)
        avg_scores = {gid: sum(pts)/len(pts) for gid, pts in sbg.items()}
        if avg_scores:
            this_avg = avg_scores.get(game_id)
            if this_avg is not None:
                if abs(this_avg - max(avg_scores.values())) < 0.01: records.append(f"Highest Avg Score ({round(this_avg,1)})")
                if abs(this_avg - min(avg_scores.values())) < 0.01: records.append(f"Lowest Avg Score ({round(this_avg,1)})")
        margins = {gid: sorted(pts,reverse=True)[0]-sorted(pts,reverse=True)[1] for gid, pts in sbg.items() if len(pts)>=2}
        if margins:
            m = margins.get(game_id)
            if m is not None:
                if m == max(margins.values()): records.append(f"Largest Win Margin ({m} pts)")
                if m == min(margins.values()): records.append(f"Smallest Win Margin ({m} pts)")

        # ── Board Records – Game Totals & Player Records ──────────────
        SPACE_CITY_CARDS = ['Ganymede Colony','Phobos Space Haven','Luna Metropolis','Dawn City','Maxwell Base','Stratopolis','Stanford Torus']
        sc_ph = ','.join('?'*len(SPACE_CITY_CARDS))
        HEX_NEIGHBORS = [(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]
        cursor.execute("SELECT DISTINCT game_number FROM tiles")
        tile_games = [r[0] for r in cursor.fetchall()]
        if tile_games:
            cursor.execute("SELECT game_number, tile_type, COUNT(*) FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!='' GROUP BY game_number, tile_type")
            tile_tc = defaultdict(lambda: defaultdict(int))
            for gn, tt, cnt in cursor.fetchall(): tile_tc[gn][tt] = cnt
            cursor.execute(f"SELECT game_number, COUNT(*) FROM players_cards WHERE card IN ({sc_ph}) GROUP BY game_number", SPACE_CITY_CARDS)
            sc_game = dict(cursor.fetchall())
            def _tt(gn): return sum(tile_tc[gn].values())
            def _gr(gn): return tile_tc[gn].get('Greenery',0)
            def _ci(gn): return tile_tc[gn].get('City',0)+tile_tc[gn].get('Capital',0)+sc_game.get(gn,0)
            def _sp(gn): return tile_tc[gn].get('Special',0)
            for lbl, fn in [("Most Tiles Total",_tt),("Most Greeneries",_gr),("Most Cities",_ci),("Most Special Tiles",_sp)]:
                best = max(fn(g) for g in tile_games)
                if fn(game_number) == best: records.append(f"{lbl} ({best})")
            if sc_game:
                best = max(sc_game.values())
                if sc_game.get(game_number,0) == best: records.append(f"Most Space Cities ({best})")

            # Board player records for this game
            if game_number in tile_games:
                cursor.execute("SELECT q,r,tile_type,owner FROM tiles WHERE game_number=? AND owner IS NOT NULL AND TRIM(owner)!=''", (game_number,))
                tile_rows = cursor.fetchall()
                cursor.execute("SELECT q,r FROM tiles WHERE game_number=? AND tile_type='Greenery'", (game_number,))
                all_greens = set(cursor.fetchall())
                cursor.execute(f"SELECT player, COUNT(*) FROM players_cards WHERE game_number=? AND card IN ({sc_ph}) GROUP BY player", (game_number, *SPACE_CITY_CARDS))
                sc_player = dict(cursor.fetchall())
                by_owner = defaultdict(list); by_set = defaultdict(set)
                for q, r, tt, owner in tile_rows:
                    by_owner[owner].append((q,r,tt)); by_set[owner].add((q,r))
                # Global player bests (across all tile games)
                cursor.execute("SELECT q,r,tile_type,owner FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!=''")
                all_tile_rows = cursor.fetchall()
                cursor.execute(f"SELECT game_number, player, COUNT(*) FROM players_cards WHERE card IN ({sc_ph}) GROUP BY game_number, player", SPACE_CITY_CARDS)
                sc_all = {(gn, p): cnt for gn, p, cnt in cursor.fetchall()}
                global_by_owner = defaultdict(list); global_by_set = defaultdict(set)
                for q, r, tt, owner in all_tile_rows:
                    global_by_owner[owner].append((q,r,tt)); global_by_set[owner].add((q,r))
                # We need per-player-per-game for proper comparison; build from tiles table
                cursor.execute("SELECT game_number, q, r, tile_type, owner FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!=''")
                all_tiles_pg = cursor.fetchall()
                pg_tiles = defaultdict(list); pg_set = defaultdict(set)
                for gn, q, r, tt, owner in all_tiles_pg:
                    pg_tiles[(owner, gn)].append((q,r,tt)); pg_set[(owner, gn)].add((q,r))
                def largest_conn(tset, coords):
                    visited = set(); largest = 0
                    for coord in coords:
                        if coord in visited: continue
                        queue = [coord]; visited.add(coord); size = 0
                        while queue:
                            cq, cr = queue.pop(); size += 1
                            for dq, dr in HEX_NEIGHBORS:
                                nb = (cq+dq, cr+dr)
                                if nb in tset and nb not in visited:
                                    visited.add(nb); queue.append(nb)
                        largest = max(largest, size)
                    return largest
                global_board = {}  # (player, gn) -> {tiles, greeneries, cities, specials, sc, consec, isolated}
                for (owner, gn), tlist in pg_tiles.items():
                    coords = [(q,r) for q,r,_ in tlist]; tset = pg_set[(owner,gn)]
                    cursor.execute("SELECT q,r FROM tiles WHERE game_number=? AND tile_type='Greenery'", (gn,))
                    greens_gn = set(cursor.fetchall())
                    consec = largest_conn(tset, coords)
                    isolated = sum(1 for cq,cr in coords if not any((cq+dq,cr+dr) in tset for dq,dr in HEX_NEIGHBORS))
                    city_coords = [(q,r) for q,r,t in tlist if t in ('City','Capital')]
                    avg_adj = (sum(1 for cq,cr in city_coords for dq,dr in HEX_NEIGHBORS if (cq+dq,cr+dr) in greens_gn)/len(city_coords)) if city_coords else None
                    global_board[(owner, gn)] = {'tiles':len(tlist),'greeneries':sum(1 for _,_,t in tlist if t=='Greenery'),'cities':len(city_coords)+sc_all.get((gn,owner),0),'specials':sum(1 for _,_,t in tlist if t=='Special'),'sc':sc_all.get((gn,owner),0),'consec':consec,'isolated':isolated,'avg_adj':avg_adj}
                for lbl, key in [("Most Tiles (by one player)",  "tiles"),("Most Greeneries (by one player)","greeneries"),("Most Cities (by one player)","cities"),("Most Special Tiles (by one player)","specials"),("Most Space Cities (by one player)","sc"),("Longest Connected Group","consec"),("Most Isolated Tiles","isolated")]:
                    best = max((v[key] for v in global_board.values()), default=0)
                    if best == 0: continue
                    for (p, gn), vals in global_board.items():
                        if gn == game_number and vals[key] == best:
                            records.append(f"{lbl} – {p} ({best})")
                avg_adj_vals = [(p, gn, v['avg_adj']) for (p, gn), v in global_board.items() if v['avg_adj'] is not None]
                if avg_adj_vals:
                    best = max(v for _,_,v in avg_adj_vals)
                    for p, gn, v in avg_adj_vals:
                        if gn == game_number and abs(v - best) < 0.01:
                            records.append(f"Best Avg City Adjacency – {p} ({round(v,2)})")

        conn.close()
        return records

    def _count_records_for_games(self, game_numbers):
        """Return {game_number: count} for a list of game numbers (batch, one DB pass)."""
        from collections import defaultdict
        if not game_numbers:
            return {}

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT game_id, game_number FROM games")
        gid_to_gnum = dict(cursor.fetchall())
        gnum_to_gid = {v: k for k, v in gid_to_gnum.items()}
        target_gids = {gnum_to_gid[gn] for gn in game_numbers if gn in gnum_to_gid}
        gn_set = set(game_numbers)

        # Set of (game_number, label) so ties don't double-count the same record
        held = set()

        def mark_gid(gid, label):
            gn = gid_to_gnum.get(gid)
            if gn in gn_set: held.add((gn, label))

        def mark_gnum(gn, label):
            if gn in gn_set: held.add((gn, label))

        # Score-based player records
        score_fields = [
            ("final_points","MAX"),("final_points","MIN"),
            ("terraform_rating","MAX"),("terraform_rating","MIN"),
            ("cards_points","MAX"),("cards_points","MIN"),
            ("greenery_points","MAX"),("greenery_points","MIN"),
            ("cities_points","MAX"),("cities_points","MIN"),
            ("megacredits","MAX"),("steel","MAX"),("titanium","MAX"),
            ("plants","MAX"),("energy","MAX"),("heat","MAX"),
        ]
        for col, agg in score_fields:
            cursor.execute(f"SELECT {agg}(CAST({col} AS INTEGER)) FROM final_scores WHERE {col} IS NOT NULL AND TRIM(CAST({col} AS TEXT))!=''")
            best = cursor.fetchone()[0]
            if best is None: continue
            cursor.execute(f"SELECT DISTINCT game_id FROM final_scores WHERE CAST({col} AS INTEGER)=?", (best,))
            for (gid,) in cursor.fetchall():
                mark_gid(gid, f"{col}_{agg}")

        # Milestones & awards funded
        cursor.execute("SELECT funded_by, game_id, COUNT(*) FROM funded_milestones WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        ms_all = cursor.fetchall()
        if ms_all:
            best = max(c for _,_,c in ms_all)
            for _, gid, c in ms_all:
                if c == best: mark_gid(gid, "ms_funded")

        cursor.execute("SELECT funded_by, game_id, COUNT(*) FROM funded_awards WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        aw_all = cursor.fetchall()
        if aw_all:
            best = max(c for _,_,c in aw_all)
            for _, gid, c in aw_all:
                if c == best: mark_gid(gid, "aw_funded")

        # Awards points & M+A
        cursor.execute("SELECT player_name, game_id, awards, second_place_awards FROM final_scores")
        aw_pts = {}
        for p, gid, awds, sec in cursor.fetchall():
            a = len([x for x in (awds or "").split(",") if x.strip()])
            s = len([x for x in (sec or "").split(",") if x.strip()])
            aw_pts[(p, gid)] = a * 5 + s * 2
        if aw_pts:
            best = max(aw_pts.values())
            for (p, gid), pts in aw_pts.items():
                if pts == best: mark_gid(gid, "aw_pts")
        ms_pts = {(p,gid):c*5 for p,gid,c in ms_all}
        combined = {k: ms_pts.get(k,0)+aw_pts.get(k,0) for k in set(ms_pts)|set(aw_pts)}
        if combined:
            best = max(combined.values())
            for (p, gid), pts in combined.items():
                if pts == best: mark_gid(gid, "ma_pts")

        # Colonies built
        cursor.execute("SELECT player_name, game_id, colonies FROM final_scores WHERE colonies IS NOT NULL AND TRIM(colonies)!=''")
        col_totals = {}
        for p, gid, col_str in cursor.fetchall():
            try: col_totals[(p,gid)] = sum(int(x.split(":")[1]) for x in col_str.split(",") if ":" in x)
            except: pass
        if col_totals:
            best = max(col_totals.values())
            for (p, gid), total in col_totals.items():
                if total == best: mark_gid(gid, "colonies")

        # Worst winner
        cursor.execute("SELECT game_id, CAST(final_points AS INTEGER) FROM final_scores WHERE is_winner=1 AND final_points IS NOT NULL AND TRIM(CAST(final_points AS TEXT))!=''")
        ws = cursor.fetchall()
        if ws:
            best = min(r[1] for r in ws)
            for gid, pts in ws:
                if pts == best: mark_gid(gid, "worst_winner")

        # Generation & duration
        cursor.execute("SELECT game_number, final_generation FROM games WHERE final_generation>0")
        gen_map = dict(cursor.fetchall())
        if gen_map:
            mg = max(gen_map.values()); mn = min(gen_map.values())
            for gn, g in gen_map.items():
                if g == mg: mark_gnum(gn, "max_gen")
                if g == mn: mark_gnum(gn, "min_gen")

        for param, lbl in [("temp_maxxed","t"),("oxygen_maxxed","o"),("oceans_maxxed","c")]:
            cursor.execute(f"SELECT game_number, MIN(gen_number) FROM generations WHERE {param}=1 GROUP BY game_number")
            fd = dict(cursor.fetchall())
            if not fd: continue
            bmin = min(fd.values()); bmax = max(fd.values())
            for gn, v in fd.items():
                if v == bmin: mark_gnum(gn, f"min_{lbl}")
                if v == bmax: mark_gnum(gn, f"max_{lbl}")

        cursor.execute("SELECT game_number, duration_minutes FROM games WHERE duration_minutes>0")
        dur_map = dict(cursor.fetchall())
        if dur_map:
            md = max(dur_map.values()); mn = min(dur_map.values())
            for gn, d in dur_map.items():
                if d == md: mark_gnum(gn, "max_dur")
                if d == mn: mark_gnum(gn, "min_dur")

        # Single-gen jumps
        cursor.execute("SELECT game_number, gen_number, temp, oxygen, oceans FROM generations ORDER BY game_number, gen_number")
        ggens = defaultdict(list)
        for gn, gen, t, o, c in cursor.fetchall(): ggens[gn].append((gen,t,o,c))
        all_jumps = []
        for gn, gens in ggens.items():
            for i in range(1,len(gens)):
                dt=max(0,gens[i][1]-gens[i-1][1]); do=max(0,gens[i][2]-gens[i-1][2]); dc=max(0,gens[i][3]-gens[i-1][3])
                all_jumps.append((dt//2+do+dc, dt, do, dc, gn))
        if all_jumps:
            for idx, lbl in [(0,"jump_total"),(1,"jump_t"),(2,"jump_o"),(3,"jump_c")]:
                best = max(j[idx] for j in all_jumps)
                seen = set()
                for j in all_jumps:
                    if j[idx] == best and j[4] not in seen:
                        mark_gnum(j[4], lbl); seen.add(j[4])

        # Card play
        cursor.execute("SELECT game_id, name, MAX(gen_num), green_cards, blue_cards, red_cards FROM players_generations GROUP BY game_id, name")
        card_data = {}
        for gid, p, _, green, blue, red in cursor.fetchall():
            green=green or 0; blue=blue or 0; red=red or 0
            total=green+blue+red
            if total>0: card_data[(p,gid)]=(total,green,blue,red)
        cursor.execute("SELECT player_name, game_id, cards_points FROM final_scores WHERE cards_points IS NOT NULL AND TRIM(CAST(cards_points AS TEXT))!=''")
        cpts={(p,gid):int(pts) for p,gid,pts in cursor.fetchall()}
        if card_data:
            for idx, lbl in [(0,"max_cards"),(1,"max_green"),(2,"max_blue"),(3,"max_red")]:
                best=max(v[idx] for v in card_data.values())
                for (p,gid),vals in card_data.items():
                    if vals[idx]==best: mark_gid(gid, lbl)
            avg_pts={k:cpts[k]/v[0] for k,v in card_data.items() if k in cpts and v[0]>0}
            if avg_pts:
                best=max(avg_pts.values())
                for (p,gid),avg in avg_pts.items():
                    if avg==best: mark_gid(gid,"best_avg_card")
        cursor.execute("SELECT game_id, name, gen_num, green_cards, blue_cards, red_cards FROM players_generations ORDER BY game_id, name, gen_num")
        prev_s={}; gcb=[]
        for gid,p,gen,green,blue,red in cursor.fetchall():
            green=green or 0; blue=blue or 0; red=red or 0; k=(p,gid)
            if k in prev_s:
                pg,pb,pr=prev_s[k]; gcb.append((max(0,green-pg)+max(0,blue-pb)+max(0,red-pr),gid))
            prev_s[k]=(green,blue,red)
        if gcb:
            best=max(r[0] for r in gcb); seen=set()
            for total,gid in gcb:
                if total==best and gid not in seen: mark_gid(gid,"cards_per_gen"); seen.add(gid)

        # Tags
        TAG_NAMES=["building","space","city","power","plant","microbe","animal","science","earth","jovian","venus","wild"]
        cursor.execute("SELECT name, tags FROM corporations"); corp_tmap={n:t for n,t in cursor.fetchall()}
        cursor.execute("SELECT name, tags FROM preludes"); pre_tmap={n:t for n,t in cursor.fetchall()}
        def parse_tags(s): return [t.strip().lower() for t in s.split(",")] if s else []
        def is_tag(v):
            try: return v is not None and int(v)>0
            except: return False
        cursor.execute("SELECT pg.game_id, pg.name, pg.corporation, pg.prelude1, pg.prelude2, pg.prelude3, pg.additional_corp FROM players_games pg")
        tag_counts = defaultdict(lambda: {t:0 for t in TAG_NAMES})
        for gid,p,corp,p1,p2,p3,add_corp in cursor.fetchall():
            k=(p,gid)
            all_corps=[corp]+([c.strip() for c in add_corp.split(",") if c.strip()] if add_corp else [])
            for c in all_corps:
                for tag in parse_tags(corp_tmap.get(c,"")):
                    if tag in TAG_NAMES: tag_counts[k][tag]+=1
            all_pre=([p1] if p1 else [])+([p2] if p2 else [])+([x.strip() for x in p3.split(",") if x.strip()] if p3 else [])
            for pre in all_pre:
                for tag in parse_tags(pre_tmap.get(pre,"")):
                    if tag in TAG_NAMES: tag_counts[k][tag]+=1
        cursor.execute("SELECT pc.player, g.game_id, c.building, c.space, c.city, c.power, c.plant, c.microbe, c.animal, c.science, c.earth, c.jovian, c.venus, c.wild FROM players_cards pc JOIN cards c ON pc.card=c.name JOIN games g ON pc.game_number=g.game_number")
        for row in cursor.fetchall():
            p,gid=row[0],row[1]; k=(p,gid)
            for tag,val in zip(TAG_NAMES,row[2:]):
                if is_tag(val): tag_counts[k][tag]+=1
        for tag in TAG_NAMES:
            best=max((counts[tag] for counts in tag_counts.values()),default=0)
            if best==0: continue
            for (p,gid),counts in tag_counts.items():
                if counts[tag]==best: mark_gid(gid,f"tag_{tag}")

        # Resources (cards + corps + preludes)
        res_pg, _, _ = self._collect_resource_data(cursor)
        total_res={k:sum(v.values()) for k,v in res_pg.items()}
        if total_res:
            best=max(total_res.values())
            for (p,gn),total in total_res.items():
                if total==best: mark_gnum(gn,"res_total")
        for rt in {rt for v in res_pg.values() for rt in v}:
            best=max(v.get(rt,0) for v in res_pg.values())
            if best==0: continue
            for (p,gn),counts in res_pg.items():
                if counts.get(rt,0)==best: mark_gnum(gn,f"res_{rt}")

        # Avg score & win margin
        cursor.execute("SELECT game_id, CAST(final_points AS INTEGER) FROM final_scores WHERE final_points IS NOT NULL AND TRIM(CAST(final_points AS TEXT))!=''")
        sbg=defaultdict(list)
        for gid,pts in cursor.fetchall(): sbg[gid].append(pts)
        avg_scores={gid:sum(pts)/len(pts) for gid,pts in sbg.items()}
        if avg_scores:
            ma=max(avg_scores.values()); mn=min(avg_scores.values())
            for gid,avg in avg_scores.items():
                if abs(avg-ma)<0.01: mark_gid(gid,"max_avg")
                if abs(avg-mn)<0.01: mark_gid(gid,"min_avg")
        margins={gid:sorted(pts,reverse=True)[0]-sorted(pts,reverse=True)[1] for gid,pts in sbg.items() if len(pts)>=2}
        if margins:
            mm=max(margins.values()); mn=min(margins.values())
            for gid,m in margins.items():
                if m==mm: mark_gid(gid,"max_margin")
                if m==mn: mark_gid(gid,"min_margin")

        # Board totals
        SPACE_CITY_CARDS=['Ganymede Colony','Phobos Space Haven','Luna Metropolis','Dawn City','Maxwell Base','Stratopolis','Stanford Torus']
        sc_ph=','.join('?'*len(SPACE_CITY_CARDS))
        cursor.execute("SELECT DISTINCT game_number FROM tiles"); tile_games=[r[0] for r in cursor.fetchall()]
        if tile_games:
            cursor.execute("SELECT game_number, tile_type, COUNT(*) FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!='' GROUP BY game_number, tile_type")
            tile_tc=defaultdict(lambda: defaultdict(int))
            for gn,tt,cnt in cursor.fetchall(): tile_tc[gn][tt]=cnt
            cursor.execute(f"SELECT game_number, COUNT(*) FROM players_cards WHERE card IN ({sc_ph}) GROUP BY game_number", SPACE_CITY_CARDS)
            sc_game=dict(cursor.fetchall())
            def _tt(gn): return sum(tile_tc[gn].values())
            def _gr(gn): return tile_tc[gn].get('Greenery',0)
            def _ci(gn): return tile_tc[gn].get('City',0)+tile_tc[gn].get('Capital',0)+sc_game.get(gn,0)
            def _sp(gn): return tile_tc[gn].get('Special',0)
            for lbl,fn in [("b_most_tiles",_tt),("b_most_green",_gr),("b_most_cities",_ci),("b_most_special",_sp)]:
                best=max(fn(g) for g in tile_games)
                for gn in tile_games:
                    if fn(gn)==best: mark_gnum(gn,lbl)
            if sc_game:
                best=max(sc_game.values())
                for gn,c in sc_game.items():
                    if c==best: mark_gnum(gn,"b_sc")
            # Board player records
            cursor.execute("SELECT game_number, q, r, tile_type, owner FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!=''")
            pg_tiles=defaultdict(list); pg_set=defaultdict(set)
            for gn,q,r,tt,owner in cursor.fetchall():
                pg_tiles[(owner,gn)].append((q,r,tt)); pg_set[(owner,gn)].add((q,r))
            cursor.execute(f"SELECT game_number, player, COUNT(*) FROM players_cards WHERE card IN ({sc_ph}) GROUP BY game_number, player", SPACE_CITY_CARDS)
            sc_all={(gn,p):c for gn,p,c in cursor.fetchall()}
            HEX_NEIGHBORS=[(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]
            board_vals=defaultdict(lambda: defaultdict(int))
            for (owner,gn),tlist in pg_tiles.items():
                coords=[(q,r) for q,r,_ in tlist]; tset=pg_set[(owner,gn)]
                cursor.execute("SELECT q,r FROM tiles WHERE game_number=? AND tile_type='Greenery'",(gn,)); greens_gn=set(cursor.fetchall())
                visited=set(); largest=0
                for coord in coords:
                    if coord in visited: continue
                    queue=[coord]; visited.add(coord); size=0
                    while queue:
                        cq,cr=queue.pop(); size+=1
                        for dq,dr in HEX_NEIGHBORS:
                            nb=(cq+dq,cr+dr)
                            if nb in tset and nb not in visited: visited.add(nb); queue.append(nb)
                    largest=max(largest,size)
                isolated=sum(1 for cq,cr in coords if not any((cq+dq,cr+dr) in tset for dq,dr in HEX_NEIGHBORS))
                city_coords=[(q,r) for q,r,t in tlist if t in ('City','Capital')]
                board_vals[(owner,gn)]['tiles']=len(tlist); board_vals[(owner,gn)]['greeneries']=sum(1 for _,_,t in tlist if t=='Greenery')
                board_vals[(owner,gn)]['cities']=len(city_coords)+sc_all.get((gn,owner),0); board_vals[(owner,gn)]['specials']=sum(1 for _,_,t in tlist if t=='Special')
                board_vals[(owner,gn)]['sc']=sc_all.get((gn,owner),0); board_vals[(owner,gn)]['consec']=largest; board_vals[(owner,gn)]['isolated']=isolated
                board_vals[(owner,gn)]['avg_adj']=(sum(1 for cq,cr in city_coords for dq,dr in HEX_NEIGHBORS if (cq+dq,cr+dr) in greens_gn)/len(city_coords)) if city_coords else None
            for key in ['tiles','greeneries','cities','specials','sc','consec','isolated']:
                best=max((v[key] for v in board_vals.values()),default=0)
                if best==0: continue
                for (owner,gn),vals in board_vals.items():
                    if vals[key]==best: mark_gnum(gn,f"bp_{key}")
            aav=[(gn,v['avg_adj']) for (_,gn),v in board_vals.items() if v['avg_adj'] is not None]
            if aav:
                best=max(v for _,v in aav)
                for gn,v in aav:
                    if abs(v-best)<0.01: mark_gnum(gn,"bp_avg_adj")

        # Turmoil records
        cursor.execute("""
            SELECT chairman, game_id, COUNT(*) AS cnt FROM generations
            WHERE chairman IS NOT NULL AND chairman != '' AND chairman NOT IN ('None','Neutral')
            GROUP BY game_id, chairman
        """)
        _cr = cursor.fetchall()
        if _cr:
            _best = max(c for _, _, c in _cr)
            _seen = set()
            for _, gid, c in _cr:
                if c == _best and gid not in _seen: mark_gid(gid, "t_chair"); _seen.add(gid)

        cursor.execute("""
            SELECT game_id, gen_number, party_leaders FROM generations
            WHERE party_leaders IS NOT NULL AND party_leaders != ''
        """)
        _ldr_sg = defaultdict(lambda: defaultdict(int)); _ldr_gen_all = []
        for _gid, _, _ls in cursor.fetchall():
            _gc = defaultdict(int)
            for _pt in _ls.split(","):
                if ":" in _pt:
                    _, _l = _pt.split(":", 1)
                    if _l and _l not in ("None", "Neutral", ""):
                        _ldr_sg[_gid][_l] += 1; _gc[_l] += 1
            for _, _c in _gc.items(): _ldr_gen_all.append((_c, _gid))
        _ldr_sg_all = [(c, gid) for gid, _d in _ldr_sg.items() for _, c in _d.items()]
        for _lbl, _data in [("t_ldr_sg", _ldr_sg_all), ("t_ldr_gen", _ldr_gen_all)]:
            if _data:
                _best = max(c for c, _ in _data); _seen = set()
                for c, gid in _data:
                    if c == _best and gid not in _seen: mark_gid(gid, _lbl); _seen.add(gid)

        cursor.execute("""
            SELECT name, game_id, delegates FROM players_generations
            WHERE delegates IS NOT NULL AND delegates != ''
        """)
        _del_sg = defaultdict(lambda: defaultdict(int)); _del_gen_all = []
        _dpty_sg = defaultdict(lambda: defaultdict(lambda: defaultdict(int))); _dpty_gen_all = []
        for _nm, _gid, _dstr in cursor.fetchall():
            _gt = 0
            for _pt in _dstr.split(","):
                if ":" in _pt:
                    _pty, _cs = _pt.split(":", 1)
                    try:
                        _cv = int(_cs); _gt += _cv
                        _dpty_sg[_gid][_nm][_pty] += _cv; _dpty_gen_all.append((_cv, _gid))
                    except: pass
            if _gt: _del_sg[_gid][_nm] += _gt; _del_gen_all.append((_gt, _gid))
        _del_sg_all   = [(c, gid) for gid, _d in _del_sg.items() for _, c in _d.items()]
        _dpty_sg_all  = [(c, gid) for gid, _pd in _dpty_sg.items()
                         for _p, _pts in _pd.items() for _, c in _pts.items()]
        for _lbl, _data in [("t_del_sg", _del_sg_all), ("t_del_gen", _del_gen_all),
                             ("t_dpty_sg", _dpty_sg_all), ("t_dpty_gen", _dpty_gen_all)]:
            if _data:
                _best = max(c for c, _ in _data); _seen = set()
                for c, gid in _data:
                    if c == _best and gid not in _seen: mark_gid(gid, _lbl); _seen.add(gid)

        conn.close()
        return {gn: sum(1 for g, _ in held if g == gn) for gn in game_numbers}

    def _get_player_records(self, player_name):
        """Return list of (category, record, value, game_number) tuples for records held by player_name."""
        from collections import defaultdict
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        results = []

        cursor.execute("SELECT game_id, game_number FROM games")
        gid_to_gnum = dict(cursor.fetchall())

        # ── Player Records ────────────────────────────────────────────
        for cat, lbl, col, agg in [
            ("Player Records","Highest Final Score",          "final_points",    "MAX"),
            ("Player Records","Highest TR",                   "terraform_rating","MAX"),
            ("Player Records","Highest Card Points",          "cards_points",    "MAX"),
            ("Player Records","Highest Greenery Points",      "greenery_points", "MAX"),
            ("Player Records","Highest City Points",          "cities_points",   "MAX"),
            ("Player Records","Highest MC Production",        "megacredits",     "MAX"),
            ("Player Records","Highest Steel Production",     "steel",           "MAX"),
            ("Player Records","Highest Titanium Production",  "titanium",        "MAX"),
            ("Player Records","Highest Plant Production",     "plants",          "MAX"),
            ("Player Records","Highest Energy Production",    "energy",          "MAX"),
            ("Player Records","Highest Heat Production",      "heat",            "MAX"),
            ("Worst Performances","Lowest Final Score",       "final_points",    "MIN"),
            ("Worst Performances","Lowest TR",                "terraform_rating","MIN"),
            ("Worst Performances","Lowest Card Points",       "cards_points",    "MIN"),
            ("Worst Performances","Lowest Greenery Points",   "greenery_points", "MIN"),
            ("Worst Performances","Lowest City Points",       "cities_points",   "MIN"),
        ]:
            cursor.execute(f"SELECT {agg}(CAST({col} AS INTEGER)) FROM final_scores WHERE {col} IS NOT NULL AND TRIM(CAST({col} AS TEXT))!=''")
            best = cursor.fetchone()[0]
            if best is None: continue
            cursor.execute(f"SELECT game_id FROM final_scores WHERE player_name=? AND CAST({col} AS INTEGER)=?", (player_name, best))
            for (gid,) in cursor.fetchall():
                results.append((cat, lbl, str(best), gid_to_gnum.get(gid, "?")))

        # Milestones & Awards funded
        cursor.execute("SELECT funded_by, game_id, COUNT(*) FROM funded_milestones WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        ms_all = [(p, gid, c) for p, gid, c in cursor.fetchall()]
        if ms_all:
            best = max(c for _,_,c in ms_all)
            for p, gid, c in ms_all:
                if p == player_name and c == best:
                    results.append(("Player Records","Most Milestones Funded",str(c),gid_to_gnum.get(gid,"?")))
        cursor.execute("SELECT funded_by, game_id, COUNT(*) FROM funded_awards WHERE funded_by IS NOT NULL GROUP BY funded_by, game_id")
        aw_all = [(p, gid, c) for p, gid, c in cursor.fetchall()]
        if aw_all:
            best = max(c for _,_,c in aw_all)
            for p, gid, c in aw_all:
                if p == player_name and c == best:
                    results.append(("Player Records","Most Awards Funded",str(c),gid_to_gnum.get(gid,"?")))

        # Awards Points & M+A Points
        cursor.execute("SELECT player_name, game_id, awards, second_place_awards FROM final_scores")
        aw_pts = {}
        for p, gid, awds, sec in cursor.fetchall():
            a = len([x for x in (awds or "").split(",") if x.strip()])
            s = len([x for x in (sec or "").split(",") if x.strip()])
            aw_pts[(p, gid)] = a * 5 + s * 2
        if aw_pts:
            best = max(aw_pts.values())
            for (p, gid), pts in aw_pts.items():
                if p == player_name and pts == best:
                    results.append(("Player Records","Most Awards Points",str(pts),gid_to_gnum.get(gid,"?")))
        ms_pts = {(p,gid):c*5 for p,gid,c in ms_all}
        combined = {k: ms_pts.get(k,0)+aw_pts.get(k,0) for k in set(ms_pts)|set(aw_pts)}
        if combined:
            best = max(combined.values())
            for (p, gid), pts in combined.items():
                if p == player_name and pts == best:
                    results.append(("Player Records","Most M+A Points",str(pts),gid_to_gnum.get(gid,"?")))

        # Colonies built
        cursor.execute("SELECT player_name, game_id, colonies FROM final_scores WHERE colonies IS NOT NULL AND TRIM(colonies)!=''")
        col_totals = {}
        for p, gid, col_str in cursor.fetchall():
            try: col_totals[(p,gid)] = sum(int(x.split(":")[1]) for x in col_str.split(",") if ":" in x)
            except: pass
        if col_totals:
            best = max(col_totals.values())
            for (p, gid), total in col_totals.items():
                if p == player_name and total == best:
                    results.append(("Player Records","Most Colonies Built",str(total),gid_to_gnum.get(gid,"?")))

        # Longest win streak
        cursor.execute("""
            SELECT pg.name, g.game_number, g.winner
            FROM players_games pg JOIN games g ON pg.game_id=g.game_id
            ORDER BY pg.name, g.game_number
        """)
        player_histories = defaultdict(list)
        for name, gn, winner in cursor.fetchall():
            player_histories[name].append((gn, winner == name))
        streak_records = {}
        for p, history in player_histories.items():
            current = 0; best = 0; best_gn = None
            for gn, won in history:
                if won:
                    current += 1
                    if current > best:
                        best = current; best_gn = gn
                else:
                    current = 0
            if best > 0:
                streak_records[p] = (best, best_gn)
        if streak_records:
            global_best_streak = max(s for s, _ in streak_records.values())
            if player_name in streak_records:
                streak, end_gn = streak_records[player_name]
                if streak == global_best_streak:
                    results.append(("Player Records", "Longest Win Streak", str(streak), end_gn))

        # ── Card Play Records ─────────────────────────────────────────
        cursor.execute("SELECT pg.game_id, g.game_number, pg.name, MAX(pg.gen_num), pg.green_cards, pg.blue_cards, pg.red_cards FROM players_generations pg JOIN games g ON pg.game_id=g.game_id GROUP BY pg.game_id, pg.name")
        card_data = {}
        for gid, gn, p, _, green, blue, red in cursor.fetchall():
            green = green or 0; blue = blue or 0; red = red or 0
            total = green + blue + red
            if total > 0: card_data[(p, gid)] = (total, green, blue, red, gn)
        cursor.execute("SELECT player_name, game_id, cards_points FROM final_scores WHERE cards_points IS NOT NULL AND TRIM(CAST(cards_points AS TEXT))!=''")
        cpts = {(p, gid): int(pts) for p, gid, pts in cursor.fetchall()}
        if card_data:
            for lbl, idx in [("Most Total Cards",0),("Fewest Total Cards",0)]:
                fn = max if "Most" in lbl else min
                best = fn(v[idx] for v in card_data.values())
                for (p, gid), vals in card_data.items():
                    if p == player_name and vals[idx] == best:
                        results.append(("Card Play",lbl,str(best),vals[4]))
            for lbl, idx in [("Most Automated Cards",1),("Most Action Cards",2),("Most Event Cards",3)]:
                best = max(v[idx] for v in card_data.values())
                for (p, gid), vals in card_data.items():
                    if p == player_name and vals[idx] == best:
                        results.append(("Card Play",lbl,str(best),vals[4]))
            avg_pts = {k: cpts[k]/v[0] for k,v in card_data.items() if k in cpts and v[0]>0}
            if avg_pts:
                best = max(avg_pts.values())
                for (p, gid), avg in avg_pts.items():
                    if p == player_name and avg == best:
                        results.append(("Card Play","Best Avg Points/Card",str(round(avg,3)),card_data[(p,gid)][4]))
            for lbl, idx in [("Highest Automated Fraction",1),("Highest Action Fraction",2),("Highest Event Fraction",3)]:
                frac_data = {k: (v[idx]/v[0], v[4]) for k,v in card_data.items() if v[0]>0}
                if frac_data:
                    best = max(f for f,_ in frac_data.values())
                    for (p, gid), (f, gn) in frac_data.items():
                        if p == player_name and abs(f - best) < 0.001:
                            results.append(("Card Play",lbl,str(round(f,3)),gn))

        # Most cards in one generation
        cursor.execute("SELECT pg.game_id, g.game_number, pg.name, pg.gen_num, pg.green_cards, pg.blue_cards, pg.red_cards FROM players_generations pg JOIN games g ON pg.game_id=g.game_id ORDER BY pg.game_id, pg.name, pg.gen_num")
        prev_s = {}; gen_card_bests = []
        for gid, gn, p, gen, green, blue, red in cursor.fetchall():
            green = green or 0; blue = blue or 0; red = red or 0
            k = (p, gid)
            if k in prev_s:
                pg, pb, pr = prev_s[k]
                gen_card_bests.append((max(0,green-pg)+max(0,blue-pb)+max(0,red-pr), gen, p, gid, gn))
            prev_s[k] = (green, blue, red)
        if gen_card_bests:
            best = max(r[0] for r in gen_card_bests)
            for total, gen, p, gid, gn in gen_card_bests:
                if p == player_name and total == best:
                    results.append(("Card Play",f"Most Cards in One Generation",f"{total} (gen {gen})",gn))

        # ── Tag Records ───────────────────────────────────────────────
        TAG_NAMES = ["building","space","city","power","plant","microbe","animal","science","earth","jovian","venus","wild"]
        cursor.execute("SELECT name, tags FROM corporations")
        corp_tmap = {n: t for n, t in cursor.fetchall()}
        cursor.execute("SELECT name, tags FROM preludes")
        pre_tmap = {n: t for n, t in cursor.fetchall()}
        def parse_tags(s): return [t.strip().lower() for t in s.split(",")] if s else []
        def is_tag(v):
            try: return v is not None and int(v) > 0
            except: return False
        cursor.execute("SELECT pg.game_id, g.game_number, pg.name, pg.corporation, pg.prelude1, pg.prelude2, pg.prelude3, pg.additional_corp FROM players_games pg JOIN games g ON pg.game_id=g.game_id")
        tag_counts = defaultdict(lambda: {t: 0 for t in TAG_NAMES})
        tag_gn = {}
        for gid, gn, p, corp, p1, p2, p3, add_corp in cursor.fetchall():
            k = (p, gid); tag_gn[k] = gn
            all_corps = [corp] + ([c.strip() for c in add_corp.split(",") if c.strip()] if add_corp else [])
            for c in all_corps:
                for tag in parse_tags(corp_tmap.get(c, "")):
                    if tag in TAG_NAMES: tag_counts[k][tag] += 1
            all_pre = ([p1] if p1 else []) + ([p2] if p2 else []) + ([x.strip() for x in p3.split(",") if x.strip()] if p3 else [])
            for pre in all_pre:
                for tag in parse_tags(pre_tmap.get(pre, "")):
                    if tag in TAG_NAMES: tag_counts[k][tag] += 1
        cursor.execute("SELECT pc.player, g.game_id, c.building, c.space, c.city, c.power, c.plant, c.microbe, c.animal, c.science, c.earth, c.jovian, c.venus, c.wild FROM players_cards pc JOIN cards c ON pc.card=c.name JOIN games g ON pc.game_number=g.game_number")
        for row in cursor.fetchall():
            p, gid = row[0], row[1]; k = (p, gid)
            for tag, val in zip(TAG_NAMES, row[2:]):
                if is_tag(val): tag_counts[k][tag] += 1
        for tag in TAG_NAMES:
            best = max((counts[tag] for counts in tag_counts.values()), default=0)
            if best == 0: continue
            for (p, gid), counts in tag_counts.items():
                if p == player_name and counts[tag] == best:
                    results.append(("Tags", f"Most {tag.capitalize()} Tags", str(best), tag_gn.get((p,gid),"?")))

        # ── Non-Standard Resource Records (cards + corps + preludes) ─────
        res_pg, _, _ = self._collect_resource_data(cursor)
        total_res = {k: sum(v.values()) for k, v in res_pg.items()}
        if total_res:
            best = max(total_res.values())
            for (p, gn), total in total_res.items():
                if p == player_name and total == best:
                    results.append(("Resources","Most Total Resources",str(total),gn))
        for rt in sorted({rt for v in res_pg.values() for rt in v}):
            best = max(v.get(rt, 0) for v in res_pg.values())
            if best == 0: continue
            for (p, gn), counts in res_pg.items():
                if p == player_name and counts.get(rt,0) == best:
                    results.append(("Resources",f"Most {rt.capitalize()} Resources",str(best),gn))

        # ── Board Records (Player) ────────────────────────────────────
        SPACE_CITY_CARDS = ['Ganymede Colony','Phobos Space Haven','Luna Metropolis','Dawn City','Maxwell Base','Stratopolis','Stanford Torus']
        sc_ph = ','.join('?'*len(SPACE_CITY_CARDS))
        HEX_NEIGHBORS = [(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]
        cursor.execute("SELECT DISTINCT game_number FROM tiles")
        tile_games = [r[0] for r in cursor.fetchall()]
        cursor.execute(f"SELECT game_number, player, COUNT(*) FROM players_cards WHERE card IN ({sc_ph}) GROUP BY game_number, player", SPACE_CITY_CARDS)
        sc_all = {(gn, p): c for gn, p, c in cursor.fetchall()}
        cursor.execute("SELECT game_number, q, r, tile_type, owner FROM tiles WHERE owner IS NOT NULL AND TRIM(owner)!=''")
        pg_tiles = defaultdict(list); pg_set = defaultdict(set)
        for gn, q, r, tt, owner in cursor.fetchall():
            pg_tiles[(owner,gn)].append((q,r,tt)); pg_set[(owner,gn)].add((q,r))
        board_data = {}
        for (owner, gn), tlist in pg_tiles.items():
            coords = [(q,r) for q,r,_ in tlist]; tset = pg_set[(owner,gn)]
            cursor.execute("SELECT q,r FROM tiles WHERE game_number=? AND tile_type='Greenery'", (gn,))
            greens_gn = set(cursor.fetchall())
            visited = set(); largest = 0
            for coord in coords:
                if coord in visited: continue
                queue = [coord]; visited.add(coord); size = 0
                while queue:
                    cq, cr = queue.pop(); size += 1
                    for dq, dr in HEX_NEIGHBORS:
                        nb = (cq+dq, cr+dr)
                        if nb in tset and nb not in visited:
                            visited.add(nb); queue.append(nb)
                largest = max(largest, size)
            isolated = sum(1 for cq,cr in coords if not any((cq+dq,cr+dr) in tset for dq,dr in HEX_NEIGHBORS))
            city_coords = [(q,r) for q,r,t in tlist if t in ('City','Capital')]
            avg_adj = (sum(1 for cq,cr in city_coords for dq,dr in HEX_NEIGHBORS if (cq+dq,cr+dr) in greens_gn)/len(city_coords)) if city_coords else None
            board_data[(owner,gn)] = {'tiles':len(tlist),'greeneries':sum(1 for _,_,t in tlist if t=='Greenery'),'cities':len(city_coords)+sc_all.get((gn,owner),0),'specials':sum(1 for _,_,t in tlist if t=='Special'),'sc':sc_all.get((gn,owner),0),'consec':largest,'isolated':isolated,'avg_adj':avg_adj}
        if board_data:
            for lbl, key in [("Most Tiles","tiles"),("Most Greeneries","greeneries"),("Most Cities","cities"),("Most Special Tiles","specials"),("Most Space Cities","sc"),("Longest Connected Group","consec"),("Most Isolated Tiles","isolated")]:
                best = max((v[key] for v in board_data.values()), default=0)
                if best == 0: continue
                for (p, gn), vals in board_data.items():
                    if p == player_name and vals[key] == best:
                        results.append(("Board",lbl,str(best),gn))
            aav = [(p,gn,v['avg_adj']) for (p,gn),v in board_data.items() if v['avg_adj'] is not None]
            if aav:
                best = max(v for _,_,v in aav)
                for p, gn, v in aav:
                    if p == player_name and abs(v-best) < 0.01:
                        results.append(("Board","Best Avg City Adjacency",str(round(v,2)),gn))

        conn.close()
        return results  # [(category, record, value, game_number)]

    def _show_game_records_badge(self, game_number):
        """Pack a compact records strip into self.content_parent."""
        records = self._get_game_records(game_number)

        outer = tk.Frame(self.content_parent, bg="#1a1a2e", padx=8, pady=4)
        outer.pack(fill="x", padx=20, pady=(0, 4))

        if not records:
            tk.Label(outer, text="No records held",
                     font=("Arial", 10, "italic"),
                     bg="#1a1a2e", fg="#888888").pack(anchor="w")
            return

        n = len(records)
        trophy = "🏆" if n >= 3 else "★"
        header = f"{trophy}  {n} record{'s' if n != 1 else ''} held"
        tk.Label(outer, text=header,
                 font=("Arial", 11, "bold"),
                 bg="#1a1a2e", fg="#ffd700").pack(anchor="w")

        # Show records wrapped across lines, comma-separated
        text = "  •  ".join(records)
        tk.Label(outer, text=text, wraplength=1140, justify="left",
                 font=("Arial", 9),
                 bg="#1a1a2e", fg="#cccccc").pack(anchor="w")

    def view_single_game(self, game_number, origin='Games'):

        # --- Fetch map info ---
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT g.map_id, m.name
            FROM games g
            JOIN maps m ON g.map_id = m.map_id
            WHERE g.game_number = ?
        """, (game_number,))
        row = cursor.fetchone()

        cursor.execute("""
            SELECT expansions
            FROM games
            WHERE game_number = ?
        """, (game_number,))
        expansion_result = cursor.fetchone()

        conn.close()

        expansions = expansion_result[0] if expansion_result else ""
        map_id, map_name = row if row else (None, "Unknown Map")

        # --- Clear all old widgets ---
        for widget in self.root.winfo_children():
            widget.destroy()

        # --- Background ---
        if map_id == 2:
            bg_file = os.path.join(ASSETS_PATH, "amazonis.jpg")
        elif map_id == 3:
            bg_file = os.path.join(ASSETS_PATH, "vastitas.jpg")
        else:
            bg_file = self.default_bg

        image = Image.open(bg_file)
        image = image.resize((1200, 600), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(image)

        self.bg_label = tk.Label(self.root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, width=1200, height=600)

        self.content_parent = self.bg_label

        # --- Scrollable container ---
        _cv = tk.Canvas(self.bg_label, highlightthickness=0, bg="black")
        _sb = tk.Scrollbar(self.bg_label, orient="vertical", command=_cv.yview)
        _sf = tk.Frame(_cv, bg="black")

        _cv.create_window((0, 0), window=_sf, anchor="nw")
        _cv.configure(yscrollcommand=_sb.set)
        _cv.pack(side="left", fill="both", expand=True)
        _sb.pack(side="right", fill="y")

        _sf.bind("<Configure>", lambda e: _cv.configure(scrollregion=_cv.bbox("all")))

        def _mw(event):
            _cv.yview_scroll(int(-1 * (event.delta / 120)), "units")

        _cv.bind("<MouseWheel>", _mw)
        _sf.bind("<MouseWheel>", _mw)

        # Point content_parent at the scroll frame so all helpers
        # (view_game_players, _show_game_records_badge, etc.) pack into it.
        self.content_parent = _sf

        # --- Header ---
        tk.Label(
            self.content_parent,
            text=f"Game {game_number} - {map_name}",
            font=("Arial", 20, "bold"),
            bg="black",
            fg="white",
            padx=20,
            pady=10
        ).pack(pady=20)

        # --- Player table ---
        self.view_game_players(game_number)

        # --- Records badge ---
        self._show_game_records_badge(game_number)

        # --- Button container ---
        button_frame = tk.Frame(self.content_parent, bg="black")
        button_frame.pack(pady=25)

        # Configure grid columns so they expand evenly
        for i in range(3):
            button_frame.grid_columnconfigure(i, weight=1)

        # --- Button definitions --- 
        buttons = [
            ("Terraform Ratings", lambda: self.view_tr_progress(game_number, origin)),
            ("Board Progress", lambda: self.view_tile_animation(game_number, origin)),
            ("Player Cards", lambda: self.view_cards_played_progress(game_number, origin)),
            ("Total Cards", lambda: self.view_cards_by_type_progress(game_number, origin)),
            ("Tags Played", lambda: self.view_tags(game_number, origin)),
            ("Endgame Data", lambda: self.view_endgame_data(game_number, origin)),
            ("Global Parameters", lambda: self.view_global_parameters(game_number, origin)),
            ("Game Duration", lambda: self.view_duration(game_number, origin)),
            ("Score Radar",  lambda: self.view_game_radar(game_number, origin)),
        ]

        if expansions and "Colonies" in expansions:
            buttons.append(("Colony Visits", lambda: self.show_colony_visits_window(game_number)))


        # --- Create dashboard tiles ---
        cols = 4

        for i, (text, cmd) in enumerate(buttons):

            row = i // cols
            col = i % cols

            tile = tk.Button(
                button_frame,
                text=text,
                command=cmd,
                width=22,
                height=1,
                font=("Arial", 12, "bold"),
                bg="#1c1c1c",
                fg="white",
                activebackground="#444",
                activeforeground="white",
                relief="raised",
                bd=3,
                cursor="hand2"
            )

            tile.grid(
                row=row,
                column=col,
                padx=15,
                pady=15,
                sticky="nsew"
            )
            tile.bind("<MouseWheel>", _mw)

        button_frame.bind("<MouseWheel>", _mw)

        if origin == 'Records':
            tk.Button(
                self.content_parent,
                text="Back",
                width=25,
                height=2,
                command=lambda: self.view_records()
            ).pack(pady=20)
        else:
            tk.Button(
                self.content_parent,
                text="Back",
                width=25,
                height=2,
                command=lambda: self.view_games()
            ).pack(pady=20)

        # Restore content_parent so subsequent clear_content() calls
        # destroy the canvas/scrollbar along with everything else.
        self.content_parent = self.bg_label

    def reset_background(self):
        image = Image.open(self.default_bg)
        image = image.resize((1200, 600), Image.Resampling.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(image)
        self.bg_label.configure(image=self.bg_photo)
        self.bg_label.image = self.bg_photo

    def view_game_radar(self, game_number, origin):
        self.clear_content()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT fs.player_name, pg.color,
                   fs.terraform_rating, fs.cards_points, fs.greenery_points,
                   fs.cities_points, fs.awards, fs.second_place_awards,
                   fs.megacredits, fs.steel, fs.titanium, fs.plants, fs.energy, fs.heat
            FROM final_scores fs
            JOIN games g  ON fs.game_id = g.game_id
            JOIN players_games pg ON pg.game_id = g.game_id AND pg.name = fs.player_name
            WHERE g.game_number = ?
            ORDER BY fs.final_points DESC
        """, (game_number,))
        rows = cursor.fetchall()

        # Milestone counts per player for this game (each funded = 5 pts)
        cursor.execute("""
            SELECT fm.funded_by, COUNT(*) FROM funded_milestones fm
            JOIN games g ON fm.game_id = g.game_id
            WHERE g.game_number = ?
            GROUP BY fm.funded_by
        """, (game_number,))
        ms_counts = {p: c for p, c in cursor.fetchall()}
        conn.close()

        if not rows:
            tk.Label(self.content_parent, text="No data for this game.",
                     bg="black", fg="white", font=("Arial", 14)).pack(pady=40)
            tk.Button(self.content_parent, text="Back",
                      command=lambda: self.view_single_game(game_number, origin)).pack()
            return

        RADAR_COLORS = {
            "Red":    "#e74c3c",
            "Green":  "#27ae60",
            "Blue":   "#2980b9",
            "Yellow": "#d4ac0d",
            "Black":  "#666666",
        }

        def si(v):
            try: return int(v) if v is not None else 0
            except: return 0

        players_data = []
        for p, color, tr, cp, gp, cityp, awds, sec, mc, st, ti, pl, en, ht in rows:
            a = len([x for x in (awds or "").split(",") if x.strip()])
            s = len([x for x in (sec or "").split(",") if x.strip()])
            ms_pts = ms_counts.get(p, 0) * 5
            players_data.append({
                'name':   p,
                'color':  RADAR_COLORS.get(color, "#888888"),
                'tr':     si(tr),
                'cards':  si(cp),
                'green':  si(gp),
                'cities': si(cityp),
                'ma':     a * 5 + s * 2 + ms_pts,
                'prod':   si(mc)+si(st)+si(ti)+si(pl)+si(en)+si(ht),
            })

        keys   = ['tr',  'cards', 'green',    'cities', 'ma',  'prod']
        labels = ['TR', 'Cards', 'Greenery', 'Cities', 'M+A', 'Production']
        # TR starts at 20 for everyone; other categories start at 0
        baselines = {'tr': 20, 'cards': 0, 'green': 0, 'cities': 0, 'ma': 0, 'prod': 0}

        def normalize(val, k):
            base = baselines[k]
            hi   = max(p[k] for p in players_data)
            if hi <= base:
                return 0.0
            return max(0.0, min(10.0, (val - base) / (hi - base) * 10))

        import numpy as np
        n        = len(labels)
        angles   = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
        angles_c = angles + angles[:1]

        # --- Header row with back button always visible ---
        top = tk.Frame(self.content_parent, bg="black")
        top.pack(fill="x", padx=10, pady=(10, 0))

        tk.Button(top, text="← Back", width=12,
                  command=lambda: self.view_single_game(game_number, origin),
                  bg="#333", fg="white", font=("Arial", 10)).pack(side="left", padx=5)

        tk.Label(top, text=f"Game {game_number} — Score Radar",
                 font=("Arial", 16, "bold"), bg="black", fg="white").pack(side="left", padx=10)

        # --- Chart ---
        fig, ax = plt.subplots(figsize=(8, 4.8), subplot_kw=dict(polar=True))

        for pd in players_data:
            vals   = [normalize(pd[k], k) for k in keys]
            vals_c = vals + vals[:1]
            ax.plot(angles_c, vals_c, "o-", linewidth=2,
                    color=pd['color'], label=pd['name'])
            ax.fill(angles_c, vals_c, alpha=0.08, color=pd['color'])

        ax.set_xticks(angles)
        ax.set_xticklabels(labels, size=11)
        ax.set_ylim(0, 10)
        ax.set_yticks([2.5, 5, 7.5, 10])
        ax.set_yticklabels(["", "", "", ""])
        ax.set_title(f"Game {game_number} — Score Breakdown", pad=14, fontsize=12)
        ax.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=10)
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=20, pady=5)

    def view_endgame_data(self, game_number, origin):

        self.clear_content()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # -------------------------------------------------------
        # GET GAME_ID FROM GAME_NUMBER
        # -------------------------------------------------------
        cursor.execute("""
            SELECT game_id
            FROM games
            WHERE game_number = ?
        """, (game_number,))

        result = cursor.fetchone()

        if result is None:
            tk.Label(self.content_parent, text="Game not found").pack()
            conn.close()
            return

        game_id = result[0]

        # -------------------------------------------------------
        # GET ALL ENDGAME DATA (ONE QUERY)
        # -------------------------------------------------------
        cursor.execute("""
            SELECT player_name,
                megacredits, steel, titanium, plants, energy, heat,
                terraform_rating, cards_points, greenery_points, cities_points,
                final_points
            FROM final_scores
            WHERE game_id = ?
            ORDER BY player_name
        """, (game_id,))

        rows = cursor.fetchall()

        conn.close()

        if not rows:
            tk.Label(self.content_parent, text="No endgame data found").pack()
            return

        # -------------------------------------------------------
        # ORGANIZE DATA
        # -------------------------------------------------------

        players = [row[0] for row in rows]

        prod_data = [
            (row[0], row[1], row[2], row[3], row[4], row[5], row[6])
            for row in rows
        ]

        point_data = [
            (row[0], row[7], row[8], row[9], row[10], row[11])
            for row in rows
        ]

        # -------------------------------------------------------
        # PRODUCTION TABLE
        # -------------------------------------------------------

        tk.Label(
            self.content_parent,
            text="Production",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        prod_types = [
            ("MC", 1, "#fff7c9", "#d7ce25"),
            ("Steel", 2, "#dec9a9", "#765a34"),
            ("Titanium", 3, "#d6d6d6", "#545454"),
            ("Plants", 4, "#c5ffc5", "#00b100"),
            ("Energy", 5, "#eec5ff", "#9c00cc"),
            ("Heat", 6, "#ffe6cc", "#ff6600")
        ]

        prod_frame = tk.Frame(self.content_parent)
        prod_frame.pack(pady=10)

        self.build_gradient_table(prod_frame, players, prod_types, prod_data)

        # -------------------------------------------------------
        # POINT TABLE
        # -------------------------------------------------------

        tk.Label(
            self.content_parent,
            text="Points",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        point_types = [
            ("Terraform Rating", 1, "#e6ffe6", "#00aa00"),
            ("Cards", 2, "#e6f2ff", "#0044cc"),
            ("Greenery", 3, "#f2ffe6", "#55aa00"),
            ("Cities", 4, "#ffe6f2", "#cc0066"),
            ("Final Points", 5, "#ffe6f2", "#ffdaaf")
        ]

        point_frame = tk.Frame(self.content_parent)
        point_frame.pack(pady=10)

        self.build_gradient_table(point_frame, players, point_types, point_data)

        # -------------------------------------------------------
        # BACK BUTTON
        # -------------------------------------------------------

        tk.Button(
            self.content_parent,
            text="Back",
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=20)

    def view_tr_progress(self, game_number, origin):
        self.clear_content()

        # --- Fetch Data ---
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT game_id
            FROM games
            WHERE game_number = ?
        """, (game_number,))

        result = cursor.fetchone()

        if result is None:
            tk.Label(self.content_parent, text="Game not found").pack()
            conn.close()
            return

        game_id = result[0]

        # Get TR progression
        cursor.execute("""
            SELECT name, gen_num, tr
            FROM players_generations
            WHERE game_id = ?
            ORDER BY gen_num
        """, (game_id,))
        rows = cursor.fetchall()

        # Get player colors
        cursor.execute("""
            SELECT name, color
            FROM players_games
            WHERE game_id = ?
        """, (game_id,))
        color_rows = cursor.fetchall()

        conn.close()

        # --- No Data ---
        if not rows:
            tk.Label(
                self.content_parent,
                text="No Terraform Rating Data Recorded",
                font=("Arial", 18),
                bg="black",
                fg="white"
            ).pack(pady=60)

            tk.Button(
                self.content_parent,
                text="Back to Game Menu",
                width=25,
                height=2,
                command=lambda: self.view_single_game(game_number, origin)
            ).pack(pady=10)

            return

        # --- Organize Data ---
        player_data = {}
        player_colors = {}

        for name, color in color_rows:
            player_colors[name] = color.lower()

        for name, gen, tf in rows:
            if name not in player_data:
                player_data[name] = {"gen": [0], "tf": [20]}  # start at TR 20

            player_data[name]["gen"].append(gen)
            player_data[name]["tf"].append(tf)

        # --- Convert TM colors to matplotlib ---
        # --- Convert TM colors to matplotlib ---
        color_map = {
            "red": "#d62728",
            "blue": "#1f77b4",
            "green": "#2ca02c",
            "yellow": "#ffdd00",
            "black": "#000000",
            "white": "#bbbbbb",
            "purple": "#9467bd",
            "orange": "#ff7f0e"
        }

        # --- Plot ---
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax = plt.subplots(figsize=(9,5), dpi=100)

        max_gen = 0

        for name, data in player_data.items():

            gens = np.array(data["gen"])
            tf_vals = np.array(data["tf"])

            max_gen = max(max_gen, max(gens))

            raw_color = player_colors.get(name, "")
            raw_color = raw_color.strip().lower()

            color = color_map.get(raw_color, raw_color if raw_color else None)

            ax.plot(
                gens,
                tf_vals,
                marker="o",
                linewidth=2,
                color=color,
                label=name
            )

        ax.set_xlabel("Generation")
        ax.set_ylabel("Terraform Rating")
        ax.set_title(f"Terraform Rating Progress (Game {game_number})")

        ax.set_xticks(range(0, max_gen + 1))

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.legend(title="Players")

        fig.tight_layout()

        # --- Embed in Tkinter ---
        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Back to Game Menu",
            width=25,
            height=2,
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=10)

    def view_tile_animation(self, game_number, origin):

        self.clear_content()

        import math
        import sqlite3
        import tkinter as tk

        HEX_SIZE = [32]

        TILE_COLORS = {
            "Ocean": "#2b6cff",
            "Greenery": "#3cb043",
            "City": "#808080",
            "Capital": "#ffffff",
            "Special": "#8b5a2b"
        }

        NORMAL_DELAY = 700
        FINAL_DELAY = 2000

        # -------------------------------
        # Fetch data
        # -------------------------------
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        c.execute("""
            SELECT game_id, map_id, final_generation, expansions
            FROM games
            WHERE game_number=?
        """, (game_number,))
        row = c.fetchone()

        if not row:
            tk.Label(self.content_parent, text="Game not found").pack()
            return

        game_id, map_id, final_gen, expansions = row

        radius = 5 if map_id == 2 else 4
        final_gen = final_gen or 0

        venus_enabled = expansions and "Venus Next" in expansions

        # --- Tiles ---
        c.execute("""
            SELECT generation, q, r, tile_type, owner
            FROM tiles_generations
            WHERE game_number=?
        """, (game_number,))
        tiles_rows = c.fetchall()

        c.execute("""
            SELECT q, r, tile_type, owner
            FROM tiles
            WHERE game_number=?
        """, (game_number,))
        final_tiles = c.fetchall()

        # --- Players ---
        c.execute("""
            SELECT name, color
            FROM players_games
            WHERE game_id=?
        """, (game_id,))
        player_colors = {name: color for name, color in c.fetchall()}

        # --- Global parameters ---
        # --- Global parameters ---
        c.execute("""
            SELECT gen_number, temp, oxygen, oceans, venus,
                temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed
            FROM generations
            WHERE game_number=?
        """, (game_number,))

        gen_data = {
            g: (temp, oxy, oce, ven, tmax, omax, ocmax, vmax)
            for g, temp, oxy, oce, ven, tmax, omax, ocmax, vmax  in c.fetchall()
        }

        # --- Terraform rating ---
        c.execute("""
            SELECT gen_num, name, tr
            FROM players_generations
            WHERE game_id=?
        """, (game_id,))

        tr_data = {}
        max_tr = 20

        for gen, name, tr in c.fetchall():
            tr_data.setdefault(gen, {})[name] = tr
            if tr > max_tr:
                max_tr = tr

        conn.close()

        # -------------------------------
        # Parameter ranges
        # -------------------------------
        if map_id == 2:
            ranges = {
                "oceans": (0, 11),
                "oxygen": (0, 18),
                "temp": (-30, 14),
                "venus": (0, 33)
            }
        else:
            ranges = {
                "oceans": (0, 9),
                "oxygen": (0, 14),
                "temp": (-30, 8),
                "venus": (0, 30)
            }

        # -------------------------------
        # Organize tiles
        # -------------------------------
        tiles_by_gen = {g: [] for g in range(1, final_gen + 1)}

        for g, q, r, t, owner in tiles_rows:
            tiles_by_gen.setdefault(g, []).append((q, r, t, owner))

        tiles_by_gen["Final"] = [(q, r, t, owner) for q, r, t, owner in final_tiles]

        frame_sequence = list(range(1, final_gen + 1)) + ["Final"]

        # -------------------------------
        # Top bar
        # -------------------------------
        top_bar = tk.Frame(self.content_parent, bg="black")
        top_bar.pack(fill="x")

        def go_back():
            if hasattr(self, "_anim_job"):
                self.content_parent.after_cancel(self._anim_job)
            self.view_single_game(game_number, origin)

        tk.Button(top_bar, text="Back", command=go_back).pack(side="left", padx=10, pady=5)

        is_playing = [True]

        def toggle_play():
            is_playing[0] = not is_playing[0]
            play_btn.config(text="Pause" if is_playing[0] else "Play")
            if is_playing[0]:
                loop()

        def step_back():
            is_playing[0] = False
            play_btn.config(text="Play")
            current_index[0] = (current_index[0] - 1) % len(frame_sequence)
            draw_frame(frame_sequence[current_index[0]])

        def step_forward():
            is_playing[0] = False
            play_btn.config(text="Play")
            current_index[0] = (current_index[0] + 1) % len(frame_sequence)
            draw_frame(frame_sequence[current_index[0]])

        tk.Button(top_bar, text="<", command=step_back).pack(side="left", padx=5)

        play_btn = tk.Button(top_bar, text="Pause", command=toggle_play)
        play_btn.pack(side="left", padx=5)

        tk.Button(top_bar, text=">", command=step_forward).pack(side="left", padx=5)

        label = tk.Label(top_bar, text="Generation 1", font=("Arial", 14), bg="black", fg="white")
        label.pack(side="left", padx=20)

        # -------------------------------
        # Main container
        # -------------------------------
        main_frame = tk.Frame(self.content_parent, bg="black")
        main_frame.pack(fill="both", expand=True)

        # --- Parameter bars ---
        bars_canvas = tk.Canvas(main_frame, width=140, bg="#444", highlightthickness=0)
        bars_canvas.pack(side="left", fill="y")
        tr_canvas = tk.Canvas(main_frame, width=120, bg="#444", highlightthickness=0)
        tr_canvas.pack(side="left", fill="y")

        # --- Main board canvas ---
        canvas = tk.Canvas(main_frame, bg="#1e1e1e")
        canvas.pack(side="left", fill="both", expand=True)

        # -------------------------------
        def draw_global_bars(frame):

            bars_canvas.delete("all")

            g = final_gen if frame == "Final" else frame

            h = bars_canvas.winfo_height()
            w = bars_canvas.winfo_width()

            bars_canvas.create_text(
                w/2, 15,
                text="Global Parameters",
                fill="white",
                font=("Arial", 10, "bold")
            )

            if g not in gen_data:
                return

            temp, oxy, oce, ven, tmax, omax, ocmax, vmax = gen_data[g]

            params = [
                ("oceans", oce, "#2b6cff", ocmax),
                ("oxygen", oxy, "#3cb043", omax),
                ("temp", temp, "#ff4d4d", tmax),
            ]

            if venus_enabled:
                params.append(("venus", ven, "#ffd700", vmax))

            bar_w = 20
            spacing = 10

            for i, (name, val, color, is_max) in enumerate(params):

                min_v, max_v = ranges[name]

                norm = (val - min_v) / (max_v - min_v)
                norm = max(0, min(1, norm))

                x0 = 10 + i * (bar_w + spacing)
                x1 = x0 + bar_w

                y1 = h - 20
                y0 = y1 - norm * (h - 60)

                bars_canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")

                # value
                bars_canvas.create_text(
                    (x0+x1)/2, y0 - 8,
                    text=str(val),
                    fill="white",
                    font=("Arial", 9, "bold")
                )

                # hatch if max
                if is_max:
                    for y in range(int(y0), int(y1), 6):
                        bars_canvas.create_line(x0, y, x1, y+6, fill="white")

                bars_canvas.create_text(
                    (x0+x1)/2, y1 + 10,
                    text=name[0].upper(),
                    fill="white"
                )

        def draw_tr_bars(frame):

            tr_canvas.delete("all")

            g = final_gen if frame == "Final" else frame

            h = tr_canvas.winfo_height()
            w = tr_canvas.winfo_width()

            tr_canvas.create_text(
                w/2, 15,
                text="Terraform Rating",
                fill="white",
                font=("Arial", 10, "bold")
            )

            if g not in tr_data:
                return

            players = list(tr_data[g].keys())

            bar_w = 20
            spacing = 10

            for i, name in enumerate(players):

                tr = tr_data[g][name]

                norm = (tr - 20) / (max_tr - 20) if max_tr > 20 else 0
                norm = max(0, min(1, norm))

                x0 = 10 + i * (bar_w + spacing)
                x1 = x0 + bar_w

                y1 = h - 20
                y0 = y1 - norm * (h - 60)

                color = player_colors.get(name, "white")

                tr_canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")

                # value
                tr_canvas.create_text(
                    (x0+x1)/2, y0 - 8,
                    text=str(tr),
                    fill="white",
                    font=("Arial", 9, "bold")
                )

                # label
                tr_canvas.create_text(
                    (x0+x1)/2, y1 + 10,
                    text=name[0],
                    fill="white"
                )

        # -------------------------------
        # Hex helpers
        # -------------------------------
        def hex_to_pixel(q, r, cx, cy):
            x = HEX_SIZE[0] * math.sqrt(3) * (q + r/2) + cx
            y = HEX_SIZE[0] * 1.5 * r + cy
            return x, y

        def hex_points(x, y):
            pts = []
            for i in range(6):
                angle = math.radians(60*i - 30)
                pts.extend([
                    x + HEX_SIZE[0] * math.cos(angle),
                    y + HEX_SIZE[0] * math.sin(angle)
                ])
            return pts

        # -------------------------------
        # Build board
        # -------------------------------
        hex_lookup = {}

        def draw_board():
            canvas.delete("all")
            hex_lookup.clear()

            canvas.update_idletasks()

            w = canvas.winfo_width()
            h = canvas.winfo_height()

            # Scale hex size to fill ~90% of the available canvas space
            cols = 2 * radius + 1
            size_from_w = (w * 0.90) / (math.sqrt(3) * cols)
            size_from_h = (h * 0.90) / (1.5 * cols + 0.5)
            HEX_SIZE[0] = max(10, int(min(size_from_w, size_from_h)))

            cx, cy = w / 2, h / 2

            for q in range(-radius, radius+1):
                r1 = max(-radius, -q-radius)
                r2 = min(radius, -q+radius)

                for rr in range(r1, r2+1):
                    x, y = hex_to_pixel(q, rr, cx, cy)

                    poly = canvas.create_polygon(
                        hex_points(x, y),
                        outline="white",
                        fill="#333",
                        width=2
                    )

                    hex_lookup[(q, rr)] = poly

        draw_board()

        # -------------------------------
        # Animation
        # -------------------------------
        current_index = [0]
        owner_dots = []

        def draw_frame(frame):

            for poly in hex_lookup.values():
                canvas.itemconfig(poly, fill="#333")

            for d in owner_dots:
                canvas.delete(d)
            owner_dots.clear()

            for q, r, tile, owner in tiles_by_gen.get(frame, []):
                if (q, r) not in hex_lookup:
                    continue

                poly = hex_lookup[(q, r)]
                if tile not in ("Reserved", "Nomad"):
                    canvas.itemconfig(poly, fill=TILE_COLORS.get(tile, "#999"))

                if tile == "Nomad":
                    coords = canvas.coords(poly)
                    xs = coords[0::2]
                    ys = coords[1::2]
                    cx = sum(xs) / 6
                    cy = sum(ys) / 6
                    owner_dots.append(canvas.create_rectangle(
                        cx-5, cy-5, cx+5, cy+5,
                        fill="#FFD700", outline=""
                    ))
                elif owner:
                    coords = canvas.coords(poly)
                    xs = coords[0::2]
                    ys = coords[1::2]
                    cx = sum(xs) / 6
                    cy = sum(ys) / 6
                    owner_dots.append(canvas.create_oval(
                        cx-5, cy-5, cx+5, cy+5,
                        fill=player_colors.get(owner, "white"),
                        outline=""
                    ))

            draw_global_bars(frame)
            draw_tr_bars(frame)

            if frame == "Final":
                label.config(text="Final")
            else:
                label.config(text=f"Generation {frame}")

        def loop():

            if not is_playing[0]:
                return

            frame = frame_sequence[current_index[0]]

            draw_frame(frame)

            delay = FINAL_DELAY if frame == "Final" else NORMAL_DELAY

            current_index[0] += 1
            if current_index[0] >= len(frame_sequence):
                current_index[0] = 0

            self._anim_job = self.content_parent.after(delay, loop)

        loop()


    def view_cards_played_progress(self, game_number, origin):
        self.clear_content()

        # --- Fetch Data ---
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT game_id
            FROM games
            WHERE game_number = ?
        """, (game_number,))

        result = cursor.fetchone()

        if result is None:
            tk.Label(self.content_parent, text="Game not found").pack()
            conn.close()
            return

        game_id = result[0]

        # Get cards played progression
        cursor.execute("""
            SELECT name, gen_num,
                (red_cards + green_cards + blue_cards) as cards_played
            FROM players_generations
            WHERE game_id = ?
            ORDER BY gen_num
        """, (game_id,))
        rows = cursor.fetchall()

        # Get player colors
        cursor.execute("""
            SELECT name, color
            FROM players_games
            WHERE game_id = ?
        """, (game_id,))
        color_rows = cursor.fetchall()

        conn.close()

        # --- No Data ---
        if not rows:
            tk.Label(
                self.content_parent,
                text="No Cards Played Data Recorded",
                font=("Arial", 18),
                bg="black",
                fg="white"
            ).pack(pady=60)

            tk.Button(
                self.content_parent,
                text="Back to Game Menu",
                width=25,
                height=2,
                command=lambda: self.view_single_game(game_number, origin)
            ).pack(pady=10)

            return

        # --- Organize Data ---
        player_data = {}
        player_colors = {}

        for name, color in color_rows:
            player_colors[name] = color.lower()

        for name, gen, cards in rows:
            if name not in player_data:
                player_data[name] = {"gen": [0], "cards": [0]}

            player_data[name]["gen"].append(gen)
            player_data[name]["cards"].append(cards)

        # --- Convert TM colors to matplotlib ---
        color_map = {
            "red": "#d62728",
            "blue": "#1f77b4",
            "green": "#2ca02c",
            "yellow": "#ffdd00",
            "black": "#000000",
            "white": "#bbbbbb",
            "purple": "#9467bd",
            "orange": "#ff7f0e"
        }

        # --- Plot ---
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax = plt.subplots(figsize=(9,5), dpi=100)

        max_gen = 0

        for name, data in player_data.items():

            gens = np.array(data["gen"])
            cards_vals = np.array(data["cards"])

            max_gen = max(max_gen, max(gens))

            raw_color = player_colors.get(name, "").strip().lower()
            color = color_map.get(raw_color, raw_color if raw_color else None)

            ax.plot(
                gens,
                cards_vals,
                marker="o",
                linewidth=2,
                color=color,
                label=name
            )

        ax.set_xlabel("Generation")
        ax.set_ylabel("Cards Played")
        ax.set_title(f"Cards Played Progress (Game {game_number})")

        ax.set_xticks(range(0, max_gen + 1))

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.legend(title="Players")

        fig.tight_layout()

        # --- Embed in Tkinter ---
        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Back to Game Menu",
            width=25,
            height=2,
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=10)

    def view_cards_by_type_progress(self, game_number, origin):

        self.clear_content()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT game_id
            FROM games
            WHERE game_number = ?
        """, (game_number,))
        result = cursor.fetchone()

        if result is None:
            tk.Label(self.content_parent, text="Game not found").pack()
            conn.close()
            return

        game_id = result[0]

        # --- Sum cards across all players per generation ---
        cursor.execute("""
            SELECT
                gen_num,
                SUM(red_cards),
                SUM(green_cards),
                SUM(blue_cards)
            FROM players_generations
            WHERE game_id = ?
            GROUP BY gen_num
            ORDER BY gen_num
        """, (game_id,))

        rows = cursor.fetchall()
        conn.close()

        if not rows:

            tk.Label(
                self.content_parent,
                text="No Card Type Data Recorded",
                font=("Arial", 18),
                bg="black",
                fg="white"
            ).pack(pady=60)

            tk.Button(
                self.content_parent,
                text="Back to Game Menu",
                width=25,
                height=2,
                command=lambda: self.view_single_game(game_number, origin)
            ).pack(pady=10)

            return

        # --- Organize Data ---
        gens = [0]
        red_vals = [0]
        green_vals = [0]
        blue_vals = [0]

        for gen, red, green, blue in rows:

            gens.append(gen)
            red_vals.append(red)
            green_vals.append(green)
            blue_vals.append(blue)

        # --- Plot ---
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax = plt.subplots(figsize=(9,5), dpi=100)

        ax.plot(
            gens,
            green_vals,
            marker="o",
            linewidth=2,
            color="#2ca02c",
            label="Automated (Green)"
        )

        ax.plot(
            gens,
            blue_vals,
            marker="o",
            linewidth=2,
            color="#1f77b4",
            label="Action / Effect (Blue)"
        )

        ax.plot(
            gens,
            red_vals,
            marker="o",
            linewidth=2,
            color="#d62728",
            label="Event (Red)"
        )

        ax.set_xlabel("Generation")
        ax.set_ylabel("Total Cards Played")
        ax.set_title(f"Total Cards Played by Type (Game {game_number})")

        ax.set_xticks(range(0, max(gens) + 1))

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ax.legend(title="Card Type")

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Back to Game Menu",
            width=25,
            height=2,
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=10)


    def view_global_parameters(self, game_number, origin):
        self.clear_content()

        # --- Fetch Data ---
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT gen_number, temp, oxygen, oceans, venus
            FROM generations
            WHERE game_number = ?
            ORDER BY gen_number
        """, (game_number,))
        rows = cursor.fetchall()

        cursor.execute("""
            SELECT map_id, expansions
            FROM games
            WHERE game_number = ?
        """, (game_number,))
        map_row = cursor.fetchone()
        conn.close()

        # --- If no data ---
        if not rows:
            tk.Label(
                self.content_parent,
                text="No Parameter Data Recorded",
                font=("Arial", 18),
                bg="black",
                fg="white"
            ).pack(pady=60)

            tk.Button(
                self.content_parent,
                text="Back to Game Menu",
                width=25,
                height=2,
                command=lambda: self.view_single_game(game_number, origin)
            ).pack(pady=10)

            return

        # --- Detect Venus Next ---
        expansions_str = map_row[1] or ""
        venus_enabled = "Venus Next" in expansions_str

        # --- Initialize with starting values ---
        gen = []
        temp = [-30]
        oxygen = [0]
        oceans = [0]
        venus = [0]

        for row in rows:
            gen.append(row[0])
            temp.append(row[1])
            oxygen.append(row[2])
            oceans.append(row[3])
            venus.append(row[4] if len(row) > 4 and row[4] is not None else 0)

        gen.append(len(gen) + 1)

        gen = np.array(gen)
        temp = np.array(temp)
        oxygen = np.array(oxygen)
        oceans = np.array(oceans)
        venus = np.array(venus)

        # --- Defined ranges ---
        if map_row[0] == 2:
            ocean_min, ocean_max = 0, 11
            temp_min, temp_max = -30, 14
            oxygen_min, oxygen_max = 0, 18
            venus_min, venus_max = 0, 33
        else:
            ocean_min, ocean_max = 0, 9
            temp_min, temp_max = -30, 8
            oxygen_min, oxygen_max = 0, 14
            venus_min, venus_max = 0, 30

        # --- Style ---
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax1 = plt.subplots(figsize=(9, 5), dpi=100)

        # Oceans
        color1 = "#1f77b4"
        line1, = ax1.plot(gen, oceans, color=color1)
        ax1.set_ylabel("Oceans", color=color1)
        ax1.set_ylim(ocean_min, ocean_max)
        ax1.tick_params(axis='y', labelcolor=color1)

        # Temperature
        ax2 = ax1.twinx()
        color2 = "#d62728"
        line2, = ax2.plot(gen, temp, color=color2)
        ax2.set_ylabel("Temperature (°C)", color=color2)
        ax2.set_ylim(temp_min, temp_max)
        ax2.tick_params(axis='y', labelcolor=color2)

        # Oxygen
        ax3 = ax1.twinx()
        color3 = "#2ca02c"
        ax3.spines.right.set_position(("axes", 1.12))
        line3, = ax3.plot(gen, oxygen, color=color3)
        ax3.set_ylabel("Oxygen (%)", color=color3)
        ax3.set_ylim(oxygen_min, oxygen_max)
        ax3.tick_params(axis='y', labelcolor=color3)

        # Venus (only if enabled)
        if venus_enabled:
            ax4 = ax1.twinx()
            ax4.spines.right.set_position(("axes", 1.24))
            color4 = "#FFD900"  # yellow

            line4, = ax4.plot(gen, venus, color=color4)
            ax4.set_ylabel("Venus (%)", color=color4)
            ax4.set_ylim(venus_min, venus_max)
            ax4.tick_params(axis='y', labelcolor=color4)

            ax4.spines["top"].set_visible(False)

        # Clean look
        ax1.spines["top"].set_visible(False)
        ax2.spines["top"].set_visible(False)
        ax3.spines["top"].set_visible(False)

        ax1.set_xlabel("Generation")
        ax1.set_title(f"Global Parameter Progress (Game {game_number})")

        # Colored grids
        ax1.yaxis.grid(True, color=color1, alpha=0.2)
        ax2.yaxis.grid(True, color=color2, alpha=0.2)
        ax3.yaxis.grid(True, color=color3, alpha=0.2)
        if venus_enabled:
            ax4.yaxis.grid(True, color=color4, alpha=0.2)

        # Legend
        lines = [line1, line2, line3]
        labels = ["Oceans", "Temperature", "Oxygen"]

        if venus_enabled:
            lines.append(line4)
            labels.append("Venus")

        ax1.legend(lines, labels, loc="upper left")

        ax1.set_xticks(gen[:-1])

        fig.tight_layout()

        # --- Embed in Tkinter ---
        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Back to Game Menu",
            width=25,
            height=2,
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=10)

    def view_duration(self, game_number, origin):
        self.clear_content()

        from datetime import datetime
        import numpy as np
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import matplotlib.pyplot as plt

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # --- Get game start time ---
        cursor.execute("""
            SELECT start_time
            FROM games
            WHERE game_number = ?
        """, (game_number,))
        result = cursor.fetchone()

        if not result or not result[0]:
            conn.close()
            tk.Label(
                self.content_parent,
                text="No Parameter Data Recorded",
                font=("Arial", 18),
                bg="black",
                fg="white"
            ).pack(pady=60)

            tk.Button(
                self.content_parent,
                text="Back to Game Menu",
                width=25,
                height=2,
                command=lambda: self.view_single_game(game_number, origin)
            ).pack(pady=10)
            return

        start_time = self._parse_time_flexible(result[0])
        if not start_time:
            conn.close()
            self.show_no_duration(game_number, origin)
            return

        # --- Get generation end times ---
        cursor.execute("""
            SELECT gen_number, end_time
            FROM generations
            WHERE game_number = ?
            ORDER BY gen_number
        """, (game_number,))

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            self.show_no_duration(game_number, origin)
            return

        gen_numbers = []
        durations = [0]

        for gen_number_db, end_time_str in rows:
            if not end_time_str:
                continue

            end_time = self._parse_time_flexible(end_time_str)
            if not end_time:
                continue
            minutes = (end_time - start_time).total_seconds() / 60
            gen_numbers.append(gen_number_db)
            durations.append(minutes)

        if not gen_numbers:
            self.show_no_duration(game_number)
            return
        
        gen_numbers.append(len(gen_numbers)+1)

        gen_numbers = np.array(gen_numbers)
        durations = np.array(durations)

        # --- Plot ---
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax = plt.subplots(figsize=(9,5), dpi=100)

        ax.plot(gen_numbers, durations, marker="o", color="#9467bd")

        ax.set_xlabel("Generation")
        ax.set_ylabel("Elapsed Time (minutes)")
        ax.set_title(f"Real-World Duration by Generation (Game {game_number})")

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        ticks = gen_numbers.copy()
        labels = [str(g) for g in gen_numbers]

        # Replace last label
        labels[-1] = "End"

        plt.xticks(ticks, labels)

        plt.ylim(0, None)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.content_parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(
            self.content_parent,
            text="Back to Game Menu",
            width=25,
            height=2,
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=10)

    def show_no_duration(self, game_number, origin):
        tk.Label(
            self.content_parent,
            text="No Generation Data Recorded",
            font=("Arial", 18),
            bg="black",
            fg="white"
        ).pack(pady=60)

        tk.Button(
            self.content_parent,
            text="Back to Game Menu",
            width=25,
            height=2,
            command=lambda: self.view_single_game(game_number, origin)
        ).pack(pady=10)

    def view_winners(self):
        import sqlite3
        from tkinter import ttk, messagebox
        import os

        self.clear_content()

        # Connect to correct DB location
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(BASE_DIR, "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                g.game_number,
                g.num_players,
                g.winner,
                pg.corporation,
                pg.prelude1,
                pg.prelude2,
                pg.prelude3,
                fs.final_points
            FROM games g
            JOIN players_games pg 
                ON g.game_id = pg.game_id 
                AND g.winner = pg.name
            JOIN final_scores fs
                ON g.game_id = fs.game_id
                AND g.winner = fs.player_name
            ORDER BY g.game_number;
        """)

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo("No Data", "No Winner Data Recorded")
            self.view_stats()
            return

        # Title
        tk.Label(
            self.content_parent,
            text="Game Winners",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=20)

        columns = (
            "Game #",
            "# Players",
            "Winner",
            "Corporation",
            "Prelude 1",
            "Prelude 2",
            "Prelude 3",
            "Final Score"
        )

        tree_frame = tk.Frame(self.content_parent)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=tree.yview)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")

        for row in rows:
            tree.insert("", "end", values=row)

        tree.pack(side="left", fill="both", expand=True)

        def _scroll_tree(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"

        tree.bind("<MouseWheel>", _scroll_tree)

        # Back button
        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.view_stats
        ).pack(pady=15)

    def view_game_players(self, game_number):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT game_id FROM games
            WHERE game_number = ?
        """, (game_number,))
        result = cursor.fetchone()

        if not result:
            tk.Label(
                self.content_parent,
                text="Game not found",
                font=("Arial", 14),
                bg="black",
                fg="white"
            ).pack(pady=20)
            conn.close()
            return

        game_id = result[0]

        # --- Fetch player data INCLUDING color ---
        cursor.execute("""
            SELECT 
                pg.name,
                pg.corporation,
                pg.prelude1,
                pg.prelude2,
                pg.prelude3,
                fs.final_points,
                pg.color
            FROM players_games pg
            LEFT JOIN final_scores fs
                ON pg.game_id = fs.game_id
                AND pg.name = fs.player_name
            WHERE pg.game_id = ?
            ORDER BY pg.name;
        """, (game_id,))

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(
                self.content_parent,
                text="No Player Data Recorded",
                font=("Arial", 14),
                bg="black",
                fg="white"
            ).pack(pady=20)
            return

        columns = ("Player", "Corporation", "Prelude 1", "Prelude 2", "Prelude 3", "Final Score")

        tree = ttk.Treeview(
            self.content_parent,
            columns=columns,
            show="headings",
            height=len(rows)
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")

        # -----------------------------
        # Define row background styles
        # -----------------------------

        tree.tag_configure("Red", background="#fb9696")
        tree.tag_configure("Green", background="#80e48a")
        tree.tag_configure("Blue", background="#6fcded")
        tree.tag_configure("Yellow", background="#eded8c")
        tree.tag_configure("Black", background="#939393")

        # Insert rows with color tag
        for row in rows:
            values = row[:-1]          # everything except color
            player_color = row[-1]     # color column

            tree.insert("", "end", values=values, tags=(player_color,))

        tree.pack(fill="x", padx=20, pady=10)

    def display_stats_table(self, title, columns, rows,
                            row_click_callback=None,
                            row_colors=None):
        """Displays a Treeview table inside self.content_parent."""

        self.clear_content()

        tk.Label(
            self.content_parent,
            text=title,
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        tree = ttk.Treeview(
            self.content_parent,
            columns=columns,
            show="headings",
            height=min(20, len(rows))
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")

        # ---- Insert rows with optional coloring ----
        for row in rows:
            player_name = row[0]  # first column assumed to be player name

            if row_colors and player_name in row_colors:
                tag_name = f"color_{player_name}"

                # Configure tag only once
                if not tree.tag_has(tag_name):
                    tree.tag_configure(tag_name, background=row_colors[player_name])

                tree.insert("", "end", values=row, tags=(tag_name,))
            else:
                tree.insert("", "end", values=row)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        # Optional: handle click on row
        if row_click_callback:
            def on_row_click(event):
                item = tree.identify_row(event.y)
                if item:
                    row_values = tree.item(item, "values")
                    row_click_callback(row_values)

            tree.bind("<Double-1>", on_row_click)

        # Back button
        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.categorical_stats
        ).pack(pady=15)


    def view_player_stats(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # ---- Main stats query ----
        cursor.execute("""
            SELECT 
                pg.name,
                COUNT(pg.game_id) AS games_played,
                SUM(CASE WHEN g.winner = pg.name THEN 1 ELSE 0 END) AS wins,
                ROUND(100.0 * SUM(CASE WHEN g.winner = pg.name THEN 1 ELSE 0 END) / COUNT(pg.game_id), 1) AS win_rate
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
            GROUP BY pg.name
            ORDER BY win_rate DESC;
        """)
        rows = cursor.fetchall()

        # ---- Pull all colors played ----
        cursor.execute("""
            SELECT pg.name, pg.color
            FROM players_games pg
        """)
        color_rows = cursor.fetchall()

        conn.close()

        # ---- Color mapping ----
        COLOR_MAP = {
            "Red": "#fb9696",
            "Green": "#80e48a",
            "Blue": "#6fcded",
            "Yellow": "#eded8c",
            "Black": "#939393"
        }

        # ---- Collect RGB values per player ----
        from collections import defaultdict
        player_colors = defaultdict(list)

        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip("#")
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        def rgb_to_hex(rgb):
            return "#{:02x}{:02x}{:02x}".format(*rgb)

        for name, color_name in color_rows:
            if color_name in COLOR_MAP:
                player_colors[name].append(hex_to_rgb(COLOR_MAP[color_name]))

        # ---- Compute average RGB per player ----
        player_avg_colors = {}

        for name, rgb_list in player_colors.items():
            if not rgb_list:
                continue

            avg_r = sum(rgb[0] for rgb in rgb_list) // len(rgb_list)
            avg_g = sum(rgb[1] for rgb in rgb_list) // len(rgb_list)
            avg_b = sum(rgb[2] for rgb in rgb_list) // len(rgb_list)

            player_avg_colors[name] = rgb_to_hex((avg_r, avg_g, avg_b))

        # ---- Add records count ----
        rec_per_player = self._count_records_per_player()
        rows_with_recs = [row + (rec_per_player.get(row[0], 0),) for row in rows]

        # ---- Send everything to table display ----
        self.display_stats_table(
            "Player Stats",
            ("Player", "Games Played", "Wins", "Win Rate (%)", "Records"),
            rows_with_recs,
            row_click_callback=self.view_player_detail,
            row_colors=player_avg_colors
        )
        

    def view_corp_stats(self):
        import sqlite3
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(BASE_DIR, "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                pg.corporation,
                COUNT(pg.game_id) AS games_played,
                SUM(CASE WHEN g.winner = pg.name THEN 1 ELSE 0 END) AS wins,
                ROUND(100.0 * SUM(CASE WHEN g.winner = pg.name THEN 1 ELSE 0 END) / COUNT(pg.game_id), 1) AS win_rate
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
            GROUP BY pg.corporation
            ORDER BY win_rate DESC;
        """)

        rows = cursor.fetchall()

        # ---- Pull all colors played ----
        cursor.execute("""
            SELECT pg.corporation, pg.color
            FROM players_games pg
        """)
        color_rows = cursor.fetchall()

        conn.close()

        # ---- Color mapping ----
        COLOR_MAP = {
            "Red": "#fb9696",
            "Green": "#80e48a",
            "Blue": "#6fcded",
            "Yellow": "#eded8c",
            "Black": "#939393"
        }

        # ---- Collect RGB values per player ----
        from collections import defaultdict
        corp_colors = defaultdict(list)

        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip("#")
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        def rgb_to_hex(rgb):
            return "#{:02x}{:02x}{:02x}".format(*rgb)

        for name, color_name in color_rows:
            if color_name in COLOR_MAP:
                corp_colors[name].append(hex_to_rgb(COLOR_MAP[color_name]))

        # ---- Compute average RGB per player ----
        player_avg_colors = {}

        for name, rgb_list in corp_colors.items():
            if not rgb_list:
                continue

            avg_r = sum(rgb[0] for rgb in rgb_list) // len(rgb_list)
            avg_g = sum(rgb[1] for rgb in rgb_list) // len(rgb_list)
            avg_b = sum(rgb[2] for rgb in rgb_list) // len(rgb_list)

            player_avg_colors[name] = rgb_to_hex((avg_r, avg_g, avg_b))

        self.display_stats_table(
            "Corporation Stats",
            ("Corporation", "Games Played", "Wins", "Win Rate (%)"),
            rows,
            row_click_callback=self.view_corp_detail,
            row_colors=player_avg_colors
        )

    def view_prelude_stats(self):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(BASE_DIR, "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT pg.name, g.winner, pg.prelude1, pg.prelude2, pg.prelude3, pg.color
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
        """)
        from collections import defaultdict as _pdd
        _pstats = _pdd(lambda: [0, 0])
        color_rows = []
        for name, winner, p1, p2, p3, color in cursor.fetchall():
            _all_pre = (([p1] if p1 else []) + ([p2] if p2 else []) +
                        ([x.strip() for x in p3.split(",") if x.strip()] if p3 else []))
            for pre in _all_pre:
                _pstats[pre][0] += 1
                if winner == name:
                    _pstats[pre][1] += 1
                if color:
                    color_rows.append((pre, color))
        rows = sorted(
            [(pre, played, wins, round(100.0 * wins / played, 1) if played else 0.0)
             for pre, (played, wins) in _pstats.items()],
            key=lambda r: -r[3]
        )

        conn.close()

        # ---- Color mapping ----
        COLOR_MAP = {
            "Red": "#fb9696",
            "Green": "#80e48a",
            "Blue": "#6fcded",
            "Yellow": "#eded8c",
            "Black": "#939393"
        }

        # ---- Collect RGB values per player ----
        from collections import defaultdict
        corp_colors = defaultdict(list)

        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip("#")
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        def rgb_to_hex(rgb):
            return "#{:02x}{:02x}{:02x}".format(*rgb)

        for name, color_name in color_rows:
            if color_name in COLOR_MAP:
                corp_colors[name].append(hex_to_rgb(COLOR_MAP[color_name]))

        # ---- Compute average RGB per player ----
        player_avg_colors = {}

        for name, rgb_list in corp_colors.items():
            if not rgb_list:
                continue

            avg_r = sum(rgb[0] for rgb in rgb_list) // len(rgb_list)
            avg_g = sum(rgb[1] for rgb in rgb_list) // len(rgb_list)
            avg_b = sum(rgb[2] for rgb in rgb_list) // len(rgb_list)

            player_avg_colors[name] = rgb_to_hex((avg_r, avg_g, avg_b))

        self.display_stats_table(
            "Prelude Stats",
            ("Prelude", "Games Played", "Wins", "Win Rate (%)"),
            rows,
            row_click_callback=self.view_prelude_detail,
            row_colors=player_avg_colors
        )

    def view_colony_stats(self):
        import sqlite3
        import os
        from collections import defaultdict

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(BASE_DIR, "terraforming_mars.db")

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # ---- Colony Colors ----
        colony_colors = {
            "Callisto": "#DB29FE",
            "Ceres": "#7E6138",
            "Enceladus": "#A7FF33",
            "Europa": "#00B2CA",
            "Ganymede": "#1FB61C",
            "Io": "#C63F00",
            "Luna": "#68999C",
            "Miranda": "#055A05",
            "Pluto": "#B41F69",
            "Titan": "#FFDD00",
            "Triton": "#454545",
        }

        # ---- Utility color helpers ----
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip("#")
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

        def rgb_to_hex(rgb):
            return "#{:02x}{:02x}{:02x}".format(*rgb)

        def lighten(hex_color, factor=0.45):
            r, g, b = hex_to_rgb(hex_color)
            r = int(r + (255 - r) * factor)
            g = int(g + (255 - g) * factor)
            b = int(b + (255 - b) * factor)
            return rgb_to_hex((r, g, b))

        colony_row_colors = {
            c: lighten(color) for c, color in colony_colors.items()
        }

        # ---- Games where colonies were available ----
        cursor.execute("""
            SELECT game_number, selected_colonies_list
            FROM games
        """)
        games_data = cursor.fetchall()

        colony_games_available = defaultdict(int)
        colony_generations_available = defaultdict(int)

        game_colonies = {}

        for game_number, colony_list in games_data:

            if not colony_list:
                continue

            colonies = [c.strip() for c in colony_list.split(",")]

            game_colonies[game_number] = colonies

            for colony in colonies:
                colony_games_available[colony] += 1

            cursor.execute("""
                SELECT COUNT(*) 
                FROM generations 
                WHERE game_number=?
            """, (game_number,))
            gen_count = cursor.fetchone()[0]

            for colony in colonies:
                colony_generations_available[colony] += gen_count

        # ---- Colonies Built ----
        cursor.execute("""
            SELECT game_id, colonies
            FROM final_scores
        """)
        rows = cursor.fetchall()

        colony_built = defaultdict(int)

        for game_id, colony_string in rows:

            if not colony_string:
                continue

            parts = colony_string.split(",")

            for part in parts:
                try:
                    name, value = part.split(":")
                    colony_built[name] += int(value)
                except:
                    continue

        # ---- Trades ----
        cursor.execute("""
            SELECT game_number, colonies_visited
            FROM generations
        """)
        rows = cursor.fetchall()

        colony_trades = defaultdict(int)

        for game_number, visited in rows:

            if not visited:
                continue

            visited_list = [c.strip() for c in visited.split(",")]

            for colony in visited_list:
                colony_trades[colony] += 1

        conn.close()

        # ---- Build rows ----
        rows = []

        for colony in colony_colors.keys():

            games_available = colony_games_available.get(colony, 0)
            built = colony_built.get(colony, 0)
            gens_available = colony_generations_available.get(colony, 0)
            trades = colony_trades.get(colony, 0)

            colonies_per_game = round(built / games_available, 2) if games_available else 0
            trade_freq = round(trades / gens_available, 3) if gens_available else 0

            rows.append((
                colony,
                games_available,
                built,
                colonies_per_game,
                trade_freq
            ))

        # ---- Sort by trade frequency ----
        rows.sort(key=lambda x: x[3], reverse=True)

        # ---- Display ----
        self.display_stats_table(
            "Colony Stats",
            ("Colony", "Games Available", "Colonies Built", "Colonies / Game", "Trade Frequency"),
            rows,
            row_click_callback=self.view_colony_detail,
            row_colors=colony_row_colors
        )


    def view_average_global_parameters(self):

        self.clear_content()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT g.game_number, g.map_id,
                gen.gen_number, gen.temp, gen.oxygen, gen.oceans
            FROM generations gen
            JOIN games g ON gen.game_number = g.game_number
            ORDER BY g.game_number, gen.gen_number
        """)

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(
                self.content_parent,
                text="No Parameter Data Recorded",
                font=("Arial", 18),
                bg="black",
                fg="white"
            ).pack(pady=60)
            return

        # -----------------------------
        # Organize games
        # -----------------------------
        games = {}

        for game, map_id, gen, temp, oxy, oce in rows:

            if game not in games:
                games[game] = {
                    "map": map_id,
                    "gen": [],
                    "temp": [],
                    "oxy": [],
                    "oce": []
                }

            games[game]["gen"].append(gen)
            games[game]["temp"].append(temp)
            games[game]["oxy"].append(oxy)
            games[game]["oce"].append(oce)

        progress_grid = np.linspace(0,1,100)

        temp_curves = []
        oxy_curves = []
        oce_curves = []

        temp_finish = []
        oxy_finish = []
        oce_finish = []

        temp_finish_gen = []
        oxy_finish_gen = []
        oce_finish_gen = []

        last_counts = {"temp":0, "oxy":0, "oce":0}

        # -----------------------------
        # Process each game
        # -----------------------------
        for game,data in games.items():

            gen = np.array(data["gen"])
            temp = np.array(data["temp"])
            oxy = np.array(data["oxy"])
            oce = np.array(data["oce"])

            final_gen = gen.max()

            temp = np.insert(temp,0,-30)
            oxy = np.insert(oxy,0,0)
            oce = np.insert(oce,0,0)
            gen = np.insert(gen,0,0)

            gen_progress = gen/final_gen

            if data["map"] == 2:
                ocean_max = 11
                temp_max = 14
                oxy_max = 18
            else:
                ocean_max = 9
                temp_max = 8
                oxy_max = 14

            temp_norm = (temp + 30)/(temp_max+30)
            oxy_norm = oxy/oxy_max
            oce_norm = oce/ocean_max

            temp_interp = np.interp(progress_grid,gen_progress,temp_norm)
            oxy_interp = np.interp(progress_grid,gen_progress,oxy_norm)
            oce_interp = np.interp(progress_grid,gen_progress,oce_norm)

            temp_curves.append(temp_interp)
            oxy_curves.append(oxy_interp)
            oce_curves.append(oce_interp)

            # completion detection
            try:
                t_idx = np.where(temp>=temp_max)[0][0]
                t_gen = gen[t_idx]
            except:
                t_gen = final_gen

            try:
                o_idx = np.where(oxy>=oxy_max)[0][0]
                o_gen = gen[o_idx]
            except:
                o_gen = final_gen

            try:
                c_idx = np.where(oce>=ocean_max)[0][0]
                c_gen = gen[c_idx]
            except:
                c_gen = final_gen

            temp_finish_gen.append(t_gen)
            oxy_finish_gen.append(o_gen)
            oce_finish_gen.append(c_gen)

            temp_finish.append(t_gen/final_gen)
            oxy_finish.append(o_gen/final_gen)
            oce_finish.append(c_gen/final_gen)

            last_gen = max(t_gen,o_gen,c_gen)

            if t_gen == last_gen:
                last_counts["temp"] += 1
            if o_gen == last_gen:
                last_counts["oxy"] += 1
            if c_gen == last_gen:
                last_counts["oce"] += 1

        # -----------------------------
        # Averages
        # -----------------------------
        avg_temp = np.mean(temp_curves,axis=0)
        avg_oxy = np.mean(oxy_curves,axis=0)
        avg_oce = np.mean(oce_curves,axis=0)

        std_temp = np.std(temp_curves,axis=0)
        std_oxy = np.std(oxy_curves,axis=0)
        std_oce = np.std(oce_curves,axis=0)

        avg_temp_finish = np.mean(temp_finish)
        avg_oxy_finish = np.mean(oxy_finish)
        avg_oce_finish = np.mean(oce_finish)

        avg_temp_gen = np.mean(temp_finish_gen)
        avg_oxy_gen = np.mean(oxy_finish_gen)
        avg_oce_gen = np.mean(oce_finish_gen)

        total_games = len(games)

        temp_last_pct = 100*last_counts["temp"]/total_games
        oxy_last_pct = 100*last_counts["oxy"]/total_games
        oce_last_pct = 100*last_counts["oce"]/total_games

        # -----------------------------
        # Summary Table
        # -----------------------------
        table_frame = tk.Frame(self.content_parent, bg="black")
        table_frame.pack(pady=20)

        columns = ("Parameter","Avg Gen Maxed","Avg Game Progress","% Games Last")

        tree = ttk.Treeview(table_frame,columns=columns,show="headings",height=3)

        for col in columns:
            tree.heading(col,text=col)
            tree.column(col,width=180,anchor="center")

        tree.pack()

        tree.insert("", "end", values=(
            "Oceans",
            f"{avg_oce_gen:.2f}",
            f"{avg_oce_finish*100:.1f}%",
            f"{oce_last_pct:.1f}%"
        ))

        tree.insert("", "end", values=(
            "Oxygen",
            f"{avg_oxy_gen:.2f}",
            f"{avg_oxy_finish*100:.1f}%",
            f"{oxy_last_pct:.1f}%"
        ))

        tree.insert("", "end", values=(
            "Temperature",
            f"{avg_temp_gen:.2f}",
            f"{avg_temp_finish*100:.1f}%",
            f"{temp_last_pct:.1f}%"
        ))

        # -----------------------------
        # Plot
        # -----------------------------
        plt.style.use("seaborn-v0_8-whitegrid")

        fig, ax1 = plt.subplots(figsize=(9,4),dpi=100)

        color1="#1f77b4"
        color2="#d62728"
        color3="#2ca02c"

        line1, = ax1.plot(progress_grid,avg_oce,color=color1)
        ax1.fill_between(progress_grid,avg_oce-std_oce,avg_oce+std_oce,
                        color=color1,alpha=0.2)
        ax1.set_ylabel("Oceans Progress",color=color1)
        ax1.set_ylim(0,1)
        ax1.tick_params(axis='y',labelcolor=color1)

        ax2 = ax1.twinx()
        line2, = ax2.plot(progress_grid,avg_temp,color=color2)
        ax2.fill_between(progress_grid,avg_temp-std_temp,avg_temp+std_temp,
                        color=color2,alpha=0.2)
        ax2.set_ylabel("Temperature Progress",color=color2)
        ax2.set_ylim(0,1)
        ax2.tick_params(axis='y',labelcolor=color2)

        ax3 = ax1.twinx()
        ax3.spines.right.set_position(("axes",1.12))
        line3, = ax3.plot(progress_grid,avg_oxy,color=color3)
        ax3.fill_between(progress_grid,avg_oxy-std_oxy,avg_oxy+std_oxy,
                        color=color3,alpha=0.2)
        ax3.set_ylabel("Oxygen Progress",color=color3)
        ax3.set_ylim(0,1)
        ax3.tick_params(axis='y',labelcolor=color3)

        # completion markers
        ax1.axvline(avg_oce_finish,color=color1,linestyle="--",alpha=0.7)
        ax2.axvline(avg_temp_finish,color=color2,linestyle="--",alpha=0.7)
        ax3.axvline(avg_oxy_finish,color=color3,linestyle="--",alpha=0.7)

        ax1.scatter(avg_oce_finish,1,color=color1,s=80,zorder=5)
        ax2.scatter(avg_temp_finish,1,color=color2,s=80,zorder=5)
        ax3.scatter(avg_oxy_finish,1,color=color3,s=80,zorder=5)

        ax1.set_xlabel("Game Progress")
        ax1.set_xlim(0,1)
        ax1.set_xticks(np.linspace(0,1,6))
        ax1.set_xticklabels(["0%","20%","40%","60%","80%","100%"])

        ax1.set_title("Average Global Parameter Progress")

        ax1.spines["top"].set_visible(False)
        ax2.spines["top"].set_visible(False)
        ax3.spines["top"].set_visible(False)

        ax1.yaxis.grid(True,color=color1,alpha=0.2)
        ax2.yaxis.grid(True,color=color2,alpha=0.2)
        ax3.yaxis.grid(True,color=color3,alpha=0.2)

        ax1.legend(
            [line1,line2,line3],
            ["Oceans","Temperature","Oxygen"],
            loc="upper left"
        )

        fig.tight_layout()

        plot_frame = tk.Frame(self.content_parent, bg="black")
        plot_frame.pack()

        canvas = FigureCanvasTkAgg(fig, master=plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack()

        tk.Button(
            self.content_parent,
            text="Back",
            width=25,
            height=2,
            command=self.graphical_stats
        ).pack(pady=15)


    def view_player_detail(self, row_values):

        player_name = row_values[0]
        self.clear_content()

        # -------------------------------
        # Scrollable container
        # -------------------------------
        canvas = tk.Canvas(self.content_parent, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_parent, orient="vertical", command=canvas.yview)

        scroll_frame = tk.Frame(canvas)

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # -------------------------------
        # Canvas Mousewheel (page scroll)
        # -------------------------------
        def _scroll_canvas(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _scroll_canvas)
        scroll_frame.bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Player Label
        # -------------------------------
        tk.Label(
            scroll_frame,
            text=f"Player: {player_name}",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        # -------------------------------
        # Database Query
        # -------------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                g.game_number,
                pg.corporation,
                pg.prelude1,
                pg.prelude2,
                pg.prelude3,
                fs.final_points,
                pg.color,
                g.winner
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
            LEFT JOIN final_scores fs 
                ON fs.game_id = pg.game_id
                AND fs.player_name = pg.name
            WHERE pg.name = ?
            ORDER BY g.game_number
        """, (player_name,))

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(
                scroll_frame,
                text="No data for this player",
                font=("Arial", 14),
                bg="black",
                fg="white"
            ).pack(pady=20)
            return

        # -------------------------------
        # Table
        # -------------------------------
        # Compute player records once here so the game history column and
        # the records table at the bottom both use the same data.
        player_records = self._get_player_records(player_name)
        _pr_by_game = {}
        for _cat, _rec, _val, _gn in player_records:
            if _gn != "?":
                _pr_by_game[_gn] = _pr_by_game.get(_gn, 0) + 1

        game_numbers = [r[0] for r in rows]

        columns = ("Game #", "Corporation", "Prelude 1", "Prelude 2", "Prelude 3", "Final Points", "Records")
        tree = ttk.Treeview(scroll_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=110, anchor="center")
        tree.column("Records", width=70, anchor="center")

        tree.pack(fill="x", padx=20, pady=10)

        # Attach scrollbar directly to tree
        tree_scroll = tk.Scrollbar(scroll_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree_scroll.pack(side="right", padx=(0, 20))

        # -------------------------------
        # Tree Mousewheel (table-only scroll)
        # -------------------------------
        def _scroll_tree(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"   # 🔥 prevents event from bubbling to canvas

        tree.bind("<MouseWheel>", _scroll_tree)

        # -------------------------------
        # Insert Rows
        # -------------------------------
        COLOR_MAP = {
            "Red": "#fb9696",
            "Green": "#80e48a",
            "Blue": "#6fcded",
            "Yellow": "#eded8c",
            "Black": "#939393"
        }

        def shade_color(hex_color, factor):
            hex_color = hex_color.lstrip("#")
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r = int(r * factor)
            g = int(g * factor)
            b = int(b * factor)
            return f"#{r:02x}{g:02x}{b:02x}"

        bold_font = ("Arial", 10, "bold")

        for i, row in enumerate(rows):
            game_number, corp, p1, p2, p3, points, color_name, winner = row

            base_color = COLOR_MAP.get(color_name, "#cccccc")
            factor = 0.92 if i % 2 == 0 else 1.0
            shaded_color = shade_color(base_color, factor)

            tag_name = f"game_{i}"
            tree.tag_configure(tag_name, background=shaded_color)

            if winner == player_name:
                tree.tag_configure(tag_name, font=bold_font)

            rec_count = _pr_by_game.get(game_number, 0)
            rec_display = str(rec_count) if rec_count else "–"
            tree.insert(
                "",
                "end",
                values=(game_number, corp, p1, p2, p3, points, rec_display),
                tags=(tag_name,)
            )

        # -------------------------------
        # Spider / Radar Chart
        # -------------------------------
        conn2 = sqlite3.connect(DB_NAME)
        cur2 = conn2.cursor()
        cur2.execute("""
            SELECT fs.player_name, fs.game_id,
                   fs.terraform_rating, fs.cards_points, fs.greenery_points,
                   fs.cities_points, fs.awards, fs.second_place_awards,
                   fs.megacredits, fs.steel, fs.titanium, fs.plants, fs.energy, fs.heat
            FROM final_scores fs
            WHERE fs.terraform_rating IS NOT NULL AND fs.final_points IS NOT NULL
        """)
        all_fs = cur2.fetchall()

        # Milestone points per (player, game_id) — each funded milestone = 5 pts
        cur2.execute("""
            SELECT funded_by, game_id, COUNT(*) * 5
            FROM funded_milestones WHERE funded_by IS NOT NULL
            GROUP BY funded_by, game_id
        """)
        _ms_pts = {(p, gid): pts for p, gid, pts in cur2.fetchall()}
        conn2.close()

        from collections import defaultdict as _dd

        def _si(v):
            try: return int(v) if v is not None else 0
            except: return 0

        _radar_data = _dd(list)
        for p, gid, tr, cp, gp, cityp, awds, sec, mc, st, ti, pl, en, ht in all_fs:
            a = len([x for x in (awds or "").split(",") if x.strip()])
            s = len([x for x in (sec or "").split(",") if x.strip()])
            _radar_data[p].append({
                'tr':     _si(tr),
                'cards':  _si(cp),
                'green':  _si(gp),
                'cities': _si(cityp),
                'ma':     a * 5 + s * 2 + _ms_pts.get((p, gid), 0),
                'prod':   _si(mc)+_si(st)+_si(ti)+_si(pl)+_si(en)+_si(ht),
            })

        _rkeys = ['tr', 'cards', 'green', 'cities', 'ma', 'prod']
        _rlbls = ['TR', 'Cards', 'Greenery', 'Cities', 'M+A', 'Production']

        # Compute per-player averages for everyone
        _all_avgs = {p: {k: sum(g[k] for g in gs)/len(gs) for k in _rkeys}
                     for p, gs in _radar_data.items() if gs}

        # Anchor min-max bounds to players with 10+ games only —
        # prevents occasional players with extreme single games from
        # compressing everyone else's values.
        _anchor = {p: v for p, v in _all_avgs.items() if len(_radar_data[p]) >= 10}
        if len(_anchor) < 2:          # fall back if not enough qualifying players
            _anchor = _all_avgs

        def _minmax(val, k):
            mean = sum(v[k] for v in _anchor.values()) / len(_anchor)
            hi   = max(v[k] for v in _anchor.values())
            if hi <= mean:
                return 5.0
            return max(0.0, min(10.0, 5.0 + (val - mean) / (hi - mean) * 5.0))

        if player_name in _all_avgs:
            avgs_r   = _all_avgs[player_name]
            pvals    = [_minmax(avgs_r[k], k) for k in _rkeys]
            n_ax     = len(_rlbls)
            angles   = np.linspace(0, 2 * np.pi, n_ax, endpoint=False).tolist()
            angles_c = angles + angles[:1]
            pvals_c  = pvals  + pvals[:1]

            fig_r, ax_r = plt.subplots(figsize=(6, 5), subplot_kw=dict(polar=True))

            # Other 10+ game players in grey for context
            for other, ov in _anchor.items():
                if other == player_name:
                    continue
                vv = [_minmax(ov[k], k) for k in _rkeys] + [_minmax(ov[_rkeys[0]], _rkeys[0])]
                ax_r.plot(angles_c, vv, color="#cccccc", linewidth=0.8, alpha=0.5)
                ax_r.fill(angles_c, vv, alpha=0.04, color="#cccccc")

            # This player
            ax_r.plot(angles_c, pvals_c, "o-", linewidth=2.5, color="#3498db")
            ax_r.fill(angles_c, pvals_c, alpha=0.25, color="#3498db")
            ax_r.set_xticks(angles)
            ax_r.set_xticklabels(_rlbls, size=11)
            ax_r.set_ylim(0, 10)
            ax_r.set_yticks([2.5, 5, 7.5, 10])
            ax_r.set_yticklabels(["", "", "", ""], size=7)
            ax_r.set_title(f"{player_name} — Playstyle Tendencies",
                           pad=14, fontsize=12)
            plt.tight_layout()

            canvas_r = FigureCanvasTkAgg(fig_r, master=scroll_frame)
            canvas_r.draw()
            canvas_r.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=(10, 0))
            canvas_r.get_tk_widget().bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Plot (Wins · Win Rate)
        # -------------------------------
        x = np.arange(1, len(rows) + 1)
        game_numbers = [r[0] for r in rows]
        wins = [1 if r[7] == player_name else 0 for r in rows]

        cum_wins = np.cumsum(wins)
        win_rate = cum_wins / x * 100
        current_win_rate = win_rate[-1]

        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(8, 4),
            sharex=True,
            gridspec_kw={'height_ratios': [2, 1]}
        )

        ax1.plot(x, cum_wins, marker='o', color="#1f77b4")
        ax1.set_ylabel("Cumulative Wins")

        ax2.plot(x, win_rate, marker='o', color="#ff7f0e")
        ax2.axhline(current_win_rate, linestyle='--', color="#ff7f0e", alpha=0.6)
        ax2.set_ylabel("Win Rate (%)")
        ax2.set_xlabel("Games Played")
        ax2.set_ylim(0, 100)

        max_ticks = 10
        step = max(1, len(x)//max_ticks)
        ax2.set_xticks(x[::step])
        ax2.set_xticklabels(game_numbers[::step])

        plt.tight_layout()

        canvas_plot = FigureCanvasTkAgg(fig, master=scroll_frame)
        canvas_plot.draw()
        canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)
        canvas_plot.get_tk_widget().bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Records Table
        # -------------------------------
        rec_frame = tk.Frame(scroll_frame)
        rec_frame.pack(pady=10, fill="x", padx=20)

        n_records = len(player_records)
        rec_title = f"Records Held by {player_name} ({n_records})" if n_records else f"Records Held by {player_name}"
        tk.Label(rec_frame,
                 text=rec_title,
                 font=("Arial", 14, "bold")).pack(anchor="w")

        if not player_records:
            tk.Label(rec_frame, text="No all-time records held.",
                     font=("Arial", 11, "italic")).pack(anchor="w", pady=4)
        else:
            rec_cols = ("category", "record", "value", "game")
            rec_tree = ttk.Treeview(rec_frame, columns=rec_cols, show="headings",
                                    height=min(len(player_records), 18))
            rec_tree.heading("category", text="Category")
            rec_tree.heading("record",   text="Record")
            rec_tree.heading("value",    text="Value")
            rec_tree.heading("game",     text="Game #")
            rec_tree.column("category", width=160, anchor="w")
            rec_tree.column("record",   width=260, anchor="w")
            rec_tree.column("value",    width=100, anchor="center")
            rec_tree.column("game",     width=80,  anchor="center")

            rec_vsb = ttk.Scrollbar(rec_frame, orient="vertical", command=rec_tree.yview)
            rec_tree.configure(yscrollcommand=rec_vsb.set)
            rec_tree.pack(side="left", fill="x", expand=True)
            rec_vsb.pack(side="right", fill="y")

            def _scroll_rec(event):
                rec_tree.yview_scroll(int(-1*(event.delta/120)), "units")
                return "break"
            rec_tree.bind("<MouseWheel>", _scroll_rec)

            CAT_COLORS = {
                "Player Records":    "#d4edda",
                "Worst Performances":"#f8d7da",
                "Card Play":         "#d1ecf1",
                "Tags":              "#fff3cd",
                "Resources":         "#e2d9f3",
                "Board":             "#d6eaf8",
            }
            configured_tags = set()
            prev_cat = None
            for cat, record, value, game in player_records:
                tag = cat.replace(" ", "_")
                if tag not in configured_tags:
                    rec_tree.tag_configure(tag, background=CAT_COLORS.get(cat, "#f0f0f0"))
                    configured_tags.add(tag)
                display_cat = cat if cat != prev_cat else ""
                rec_tree.insert("", "end", values=(display_cat, record, value, game), tags=(tag,))
                prev_cat = cat

            def on_rec_click(event):
                sel = rec_tree.selection()
                if not sel: return
                vals = rec_tree.item(sel[0])["values"]
                gn = vals[3]
                if gn and str(gn).isdigit():
                    self.view_single_game(int(gn), origin="Records")
            rec_tree.bind("<Double-1>", on_rec_click)

        # -------------------------------
        # Back Button
        # -------------------------------
        tk.Button(
            scroll_frame,
            text="Back",
            width=20,
            height=2,
            command=self.view_player_stats
        ).pack(pady=20)

    def view_corp_detail(self, row_values):

        corp_name = row_values[0]
        self.clear_content()

        # -------------------------------
        # Scrollable container
        # -------------------------------
        canvas = tk.Canvas(self.content_parent, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_parent, orient="vertical", command=canvas.yview)

        scroll_frame = tk.Frame(canvas)

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # -------------------------------
        # Canvas Mousewheel (page scroll)
        # -------------------------------
        def _scroll_canvas(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _scroll_canvas)
        scroll_frame.bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Player Label
        # -------------------------------
        tk.Label(
            scroll_frame,
            text=f"Corporation: {corp_name}",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        # -------------------------------
        # Database Query
        # -------------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                g.game_number,
                pg.name,
                pg.prelude1,
                pg.prelude2,
                fs.final_points,
                pg.color,
                g.winner
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
            LEFT JOIN final_scores fs 
                ON fs.game_id = pg.game_id
                AND fs.player_name = pg.name
            WHERE pg.corporation = ?
            ORDER BY g.game_number
        """, (corp_name,))

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(
                scroll_frame,
                text="No data for this corp",
                font=("Arial", 14),
                bg="black",
                fg="white"
            ).pack(pady=20)
            return

        # -------------------------------
        # Table
        # -------------------------------
        columns = ("Game #", "Player", "Prelude 1", "Prelude 2", "Final Points")
        tree = ttk.Treeview(scroll_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center")

        tree.pack(fill="x", padx=20, pady=10)

        # Attach scrollbar directly to tree
        tree_scroll = tk.Scrollbar(scroll_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree_scroll.pack(side="right", padx=(0, 20))

        # -------------------------------
        # Tree Mousewheel (table-only scroll)
        # -------------------------------
        def _scroll_tree(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"   # 🔥 prevents event from bubbling to canvas

        tree.bind("<MouseWheel>", _scroll_tree)

        # -------------------------------
        # Insert Rows
        # -------------------------------
        COLOR_MAP = {
            "Red": "#fb9696",
            "Green": "#80e48a",
            "Blue": "#6fcded",
            "Yellow": "#eded8c",
            "Black": "#939393"
        }

        def shade_color(hex_color, factor):
            hex_color = hex_color.lstrip("#")
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r = int(r * factor)
            g = int(g * factor)
            b = int(b * factor)
            return f"#{r:02x}{g:02x}{b:02x}"

        bold_font = ("Arial", 10, "bold")

        for i, row in enumerate(rows):
            game_number, player, p1, p2, points, color_name, winner = row

            base_color = COLOR_MAP.get(color_name, "#cccccc")
            factor = 0.92 if i % 2 == 0 else 1.0
            shaded_color = shade_color(base_color, factor)

            tag_name = f"game_{i}"
            tree.tag_configure(tag_name, background=shaded_color)

            if winner == player:
                tree.tag_configure(tag_name, font=bold_font)

            tree.insert(
                "",
                "end",
                values=(game_number, player, p1, p2, points),
                tags=(tag_name,)
            )

        # -------------------------------
        # Plot
        # -------------------------------
        x = np.arange(1, len(rows) + 1)
        game_numbers = [r[0] for r in rows]
        wins = [1 if r[6] == r[1] else 0 for r in rows]

        cum_wins = np.cumsum(wins)
        win_rate = cum_wins / x * 100
        current_win_rate = win_rate[-1]

        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(8, 4),
            sharex=True,
            gridspec_kw={'height_ratios': [2, 1]}
        )

        ax1.plot(x, cum_wins, marker='o')
        ax1.set_ylabel("Cumulative Wins")

        ax2.plot(x, win_rate, marker='o')
        ax2.axhline(current_win_rate, linestyle='--')
        ax2.set_ylabel("Win Rate (%)")
        ax2.set_xlabel("Games Played")
        ax2.set_ylim(0, 100)

        max_ticks = 10
        step = max(1, len(x)//max_ticks)
        ax2.set_xticks(x[::step])
        ax2.set_xticklabels(game_numbers[::step])

        plt.tight_layout()

        canvas_plot = FigureCanvasTkAgg(fig, master=scroll_frame)
        canvas_plot.draw()
        canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)

        # Plot scroll should move page
        canvas_plot.get_tk_widget().bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Back Button
        # -------------------------------
        tk.Button(
            scroll_frame,
            text="Back",
            width=20,
            height=2,
            command=self.view_corp_stats
        ).pack(pady=20)

    def view_colony_detail(self, row_values):

        colony_name = row_values[0]
        self.clear_content()

        # -------------------------------
        # Scrollable container
        # -------------------------------
        canvas = tk.Canvas(self.content_parent, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_parent, orient="vertical", command=canvas.yview)

        scroll_frame = tk.Frame(canvas)

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # -------------------------------
        # Canvas Mousewheel
        # -------------------------------
        def _scroll_canvas(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _scroll_canvas)
        scroll_frame.bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Title
        # -------------------------------
        tk.Label(
            scroll_frame,
            text=f"Colony: {colony_name}",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        # -------------------------------
        # Database Query
        # -------------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # games where colony appeared
        cursor.execute("""
            SELECT game_id, game_number, selected_colonies_list
            FROM games
            ORDER BY game_number
        """)

        games = cursor.fetchall()

        valid_games = []

        for gid, gnum, colony_list in games:
            if colony_list and colony_name in colony_list:
                valid_games.append((gid, gnum))

        if not valid_games:
            tk.Label(
                scroll_frame,
                text="No data for this colony",
                font=("Arial", 14),
                bg="black",
                fg="white"
            ).pack(pady=20)
            return

        # -------------------------------
        # Build Player Table Data
        # -------------------------------
        table_rows = []

        for gid, gnum in valid_games:

            cursor.execute("""
                SELECT player_name, colonies
                FROM final_scores
                WHERE game_id = ?
            """, (gid,))

            players = cursor.fetchall()

            builders = []

            for player, colony_string in players:

                if not colony_string:
                    continue

                parts = colony_string.split(",")

                for part in parts:

                    try:
                        name, value = part.split(":")
                        value = int(value)

                        if name == colony_name and value > 0:

                            if value == 1:
                                builders.append(player)
                            else:
                                builders.append(f"{player} ({value})")

                    except:
                        continue

            builders_str = ", ".join(builders) if builders else "-"

            # -------------------------------
            # Count Total Visits
            # -------------------------------
            cursor.execute("""
                SELECT gen_number, colonies_visited
                FROM generations
                WHERE game_number = ?
            """, (gnum,))

            gen_rows = cursor.fetchall()

            total_visits = 0
            total_gens = len(gen_rows)

            for gen_num, visited in gen_rows:

                if not visited:
                    continue

                visited_list = [c.strip() for c in visited.split(",")]

                total_visits += visited_list.count(colony_name)

            visit_rate = round(total_visits / total_gens, 2) if total_gens > 0 else 0

            table_rows.append((gnum, builders_str, total_visits, visit_rate))

        # -------------------------------
        # Table
        # -------------------------------
        columns = ("Game #", "Players Building Colony", "Total Visits", "Visits / Generation")

        tree = ttk.Treeview(scroll_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=200, anchor="center")

        tree.pack(fill="x", padx=20, pady=10)

        tree_scroll = tk.Scrollbar(scroll_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree_scroll.pack(side="right", padx=(0, 20))

        def _scroll_tree(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"

        tree.bind("<MouseWheel>", _scroll_tree)

        for row in table_rows:
            tree.insert("", "end", values=row)

        # -------------------------------
        # Gather Generation Data
        # -------------------------------

        # games that actually have generation data
        cursor.execute("""
            SELECT DISTINCT game_id
            FROM players_generations
        """)

        games_with_pg = {row[0] for row in cursor.fetchall()}
        common_progress = np.linspace(0, 1, 100)

        trade_curves = []
        colony_curves = []

        for gid, gnum in valid_games:

            cursor.execute("""
                SELECT gen_number, colonies_visited
                FROM generations
                WHERE game_number = ?
                ORDER BY gen_number
            """, (gnum,))
            gens = cursor.fetchall()

            total_gens = len(gens)
            if total_gens == 0:
                continue

            progress = []
            trades = []
            cumulative_trades = 0

            for gen_num, visited in gens:

                if visited:
                    visited_list = [c.strip() for c in visited.split(",")]
                    cumulative_trades += visited_list.count(colony_name)

                progress.append(gen_num / total_gens)
                trades.append(cumulative_trades)

            # ---- trade interpolation (always included)
            trade_interp = np.interp(common_progress, progress, trades)
            trade_curves.append(trade_interp)

            # ---- colony build data
            if gid in games_with_pg:

                cursor.execute("""
                    SELECT gen_num, colonies
                    FROM players_generations
                    WHERE game_id = ?
                """, (gid,))
                rows = cursor.fetchall()

                colony_per_gen = {}

                for gen, colony_str in rows:

                    total = 0
                    parts = colony_str.split(",")

                    for part in parts:
                        try:
                            name, val = part.split(":")
                            if name == colony_name:
                                total += int(val)
                        except:
                            continue

                    colony_per_gen[gen] = colony_per_gen.get(gen, 0) + total

                colonies_curve = []
                last_val = 0

                for gen_num, _ in gens:
                    if gen_num in colony_per_gen:
                        last_val = colony_per_gen[gen_num]
                    colonies_curve.append(last_val)

                colony_interp = np.interp(common_progress, progress, colonies_curve)

                colony_curves.append(colony_interp)

        # ---- compute averages
        avg_trades = np.mean(trade_curves, axis=0)

        avg_colonies = (
            np.mean(colony_curves, axis=0)
            if colony_curves
            else np.zeros_like(common_progress)
        )

        # -------------------------------
        # Plot
        # -------------------------------
        fig, ax = plt.subplots(figsize=(8,4))

        ax.plot(common_progress, avg_trades, label="Avg Cumulative Trades")
        ax.plot(common_progress, avg_colonies, label="Avg Colonies Built")

        ax.set_xlabel("Game Progress")
        ax.set_ylabel("Average Count")

        ax.set_xlim(0,1)
        ax.legend()

        plt.tight_layout()

        canvas_plot = FigureCanvasTkAgg(fig, master=scroll_frame)
        canvas_plot.draw()
        canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)

        canvas_plot.get_tk_widget().bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Back Button
        # -------------------------------
        tk.Button(
            scroll_frame,
            text="Back",
            width=20,
            height=2,
            command=self.view_colony_stats
        ).pack(pady=20)

    def view_prelude_detail(self, row_values):

        prelude_name = row_values[0]
        self.clear_content()

        # -------------------------------
        # Scrollable container
        # -------------------------------
        canvas = tk.Canvas(self.content_parent, highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_parent, orient="vertical", command=canvas.yview)

        scroll_frame = tk.Frame(canvas)

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # -------------------------------
        # Canvas Mousewheel (page scroll)
        # -------------------------------
        def _scroll_canvas(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _scroll_canvas)
        scroll_frame.bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Prelude Label
        # -------------------------------
        tk.Label(
            scroll_frame,
            text=f"Prelude: {prelude_name}",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        # -------------------------------
        # Database Query
        # -------------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                g.game_number,
                pg.name,
                pg.corporation,
                pg.prelude1,
                pg.prelude2,
                pg.prelude3,
                fs.final_points,
                pg.color,
                g.winner
            FROM players_games pg
            JOIN games g ON pg.game_id = g.game_id
            LEFT JOIN final_scores fs 
                ON fs.game_id = pg.game_id
                AND fs.player_name = pg.name
            WHERE 
                pg.prelude1 = ?
                OR pg.prelude2 = ?
                OR pg.prelude3 = ?
            ORDER BY g.game_number
        """, (prelude_name, prelude_name, prelude_name))

        rows = cursor.fetchall()
        conn.close()

        if not rows:
            tk.Label(
                scroll_frame,
                text="No data for this prelude",
                font=("Arial", 14),
                bg="black",
                fg="white"
            ).pack(pady=20)
            return

        # -------------------------------
        # Table
        # -------------------------------
        columns = ("Game #", "Player", "Corporation", "Other Preludes", "Final Points")
        tree = ttk.Treeview(scroll_frame, columns=columns, show="headings", height=10)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor="center")

        tree.pack(fill="x", padx=20, pady=10)

        tree_scroll = tk.Scrollbar(scroll_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=tree_scroll.set)
        tree_scroll.pack(side="right", padx=(0, 20))

        # -------------------------------
        # Tree Mousewheel
        # -------------------------------
        def _scroll_tree(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"

        tree.bind("<MouseWheel>", _scroll_tree)

        # -------------------------------
        # Insert Rows
        # -------------------------------
        COLOR_MAP = {
            "Red": "#fb9696",
            "Green": "#80e48a",
            "Blue": "#6fcded",
            "Yellow": "#eded8c",
            "Black": "#939393"
        }

        def shade_color(hex_color, factor):
            hex_color = hex_color.lstrip("#")
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r = int(r * factor)
            g = int(g * factor)
            b = int(b * factor)
            return f"#{r:02x}{g:02x}{b:02x}"

        bold_font = ("Arial", 10, "bold")

        for i, row in enumerate(rows):

            game_number, player, corp, p1, p2, p3, points, color_name, winner = row

            preludes = [p1, p2, p3]
            other_preludes = [p for p in preludes if p and p != prelude_name]
            other_text = ", ".join(other_preludes) if other_preludes else "-"

            base_color = COLOR_MAP.get(color_name, "#cccccc")
            factor = 0.92 if i % 2 == 0 else 1.0
            shaded_color = shade_color(base_color, factor)

            tag_name = f"game_{i}"
            tree.tag_configure(tag_name, background=shaded_color)

            if winner == player:
                tree.tag_configure(tag_name, font=bold_font)

            tree.insert(
                "",
                "end",
                values=(game_number, player, corp, other_text, points),
                tags=(tag_name,)
            )

        # -------------------------------
        # Plot
        # -------------------------------
        x = np.arange(1, len(rows) + 1)
        game_numbers = [r[0] for r in rows]
        wins = [1 if r[8] == r[1] else 0 for r in rows]

        cum_wins = np.cumsum(wins)
        win_rate = cum_wins / x * 100
        current_win_rate = win_rate[-1]

        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(8, 4),
            sharex=True,
            gridspec_kw={'height_ratios': [2, 1]}
        )

        ax1.plot(x, cum_wins, marker='o')
        ax1.set_ylabel("Cumulative Wins")

        ax2.plot(x, win_rate, marker='o')
        ax2.axhline(current_win_rate, linestyle='--')
        ax2.set_ylabel("Win Rate (%)")
        ax2.set_xlabel("Games Played")
        ax2.set_ylim(0, 100)

        max_ticks = 10
        step = max(1, len(x)//max_ticks)
        ax2.set_xticks(x[::step])
        ax2.set_xticklabels(game_numbers[::step])

        plt.tight_layout()

        canvas_plot = FigureCanvasTkAgg(fig, master=scroll_frame)
        canvas_plot.draw()
        canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)

        canvas_plot.get_tk_widget().bind("<MouseWheel>", _scroll_canvas)

        # -------------------------------
        # Back Button
        # -------------------------------
        tk.Button(
            scroll_frame,
            text="Back",
            width=20,
            height=2,
            command=self.view_prelude_stats
        ).pack(pady=20)

    def view_correlations(self):
        self.clear_content()

        # --- Create scrollable canvas ---
        canvas = tk.Canvas(self.content_parent, bg="black", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_parent, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg="black")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- Title ---
        tk.Label(
            scroll_frame,
            text="Per Game Normalized Correlations",
            font=("Arial", 18),
            bg="black",
            fg="white"
        ).pack(pady=20)

        # --- Call plotting functions (pass scroll_frame!) ---
        self.plot_per_game_normalized_metrics(scroll_frame)
        self.plot_per_game_normalized_prod(scroll_frame)

        # --- Back button ---
        tk.Button(
            scroll_frame,
            text="Back",
            width=20,
            height=2,
            command=self.graphical_stats
        ).pack(pady=20)



    def plot_per_game_normalized_metrics(self, parent):

        # --- Load data ---
        conn = sqlite3.connect(DB_NAME)
        df = pd.read_sql("""
            SELECT 
                fs.game_id,
                fs.player_name,
                fs.cities_points,
                fs.cards_points,
                fs.greenery_points,
                fs.terraform_rating,
                g.winner
            FROM final_scores fs
            JOIN games g ON fs.game_id = g.game_id
        """, conn)
        conn.close()

        # --- Add is_winner column ---
        df['is_winner'] = (df['player_name'] == df['winner']).astype(int)

        # --- Metrics to analyze ---
        metrics = ['terraform_rating', 'cards_points', 'greenery_points', 'cities_points']

        # --- Convert to numeric ---
        for metric in metrics:
            df[metric] = pd.to_numeric(df[metric], errors='coerce')
        df[metrics] = df[metrics].fillna(0)

        # --- Per-game normalization (z-score) ---
        for metric in metrics:
            df[f'z_{metric}'] = df.groupby('game_id')[metric].transform(
                lambda x: (x - x.mean()) / (x.std(ddof=0) + 1e-8)
            )

        # --- Create Matplotlib figure ---
        fig, axes = plt.subplots(1, len(metrics), figsize=(12,4))  # smaller height
        if len(metrics) == 1:
            axes = [axes]

        palettes = [["#7c572f", "#ff9500"], ["#ce4242", "#0073ff"], ["#634a23", "#0ead00"], ["#A94343", "#696969"]]

        for ax, metric, palette in zip(axes, metrics, palettes):
            sns.boxplot(
                x='is_winner',
                y=f'z_{metric}',
                data=df,
                palette = palette,
                ax=ax
            )
            ax.set_xticks([0,1])
            ax.set_xticklabels(["Losers", "Winners"])
            ax.set_xlabel("")
            ax.set_title(metric.replace("_", " ").title())
            ax.set_ylabel("")

        fig.suptitle("Per-Game Normalized Metrics: Winners vs Losers", fontsize=14)
        fig.tight_layout(rect=[0, 0, 1, 0.9])

        # --- Embed figure into Tkinter ---
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=False, pady=20)


    def plot_per_game_normalized_prod(self, parent):

            # --- Load data ---
            conn = sqlite3.connect(DB_NAME)
            df = pd.read_sql("""
                SELECT 
                    fs.game_id,
                    fs.player_name,
                    fs.megacredits,
                    fs.steel,
                    fs.titanium,
                    fs.plants,
                    fs.energy,
                    fs.heat,
                    g.winner
                FROM final_scores fs
                JOIN games g ON fs.game_id = g.game_id
            """, conn)
            conn.close()

            # --- Add is_winner column ---
            df['is_winner'] = (df['player_name'] == df['winner']).astype(int)

            # --- Metrics to analyze ---
            metrics = ['megacredits', 'steel', 'titanium', 'plants', 'energy', 'heat']

            # --- Convert to numeric ---
            for metric in metrics:
                df[metric] = pd.to_numeric(df[metric], errors='coerce')
            df[metrics] = df[metrics].fillna(0)

            # --- Per-game normalization (z-score) ---
            for metric in metrics:
                df[f'z_{metric}'] = df.groupby('game_id')[metric].transform(
                    lambda x: (x - x.mean()) / (x.std(ddof=0) + 1e-8)
                )

            # --- Create Matplotlib figure ---
            fig, axes = plt.subplots(1, len(metrics), figsize=(12,4))  # smaller height
            if len(metrics) == 1:
                axes = [axes]

            palettes = [["#c66600", "#ffd000"], ["#7c7c7c", "#774b20"], ["#FFD900", "#292929"], ["#693516", "#328E28"], ["#C257C6", "#7400CC"], ["#112B9F", "#CF0000"]]

            for ax, metric, palette in zip(axes, metrics, palettes):
                sns.boxplot(
                    x='is_winner',
                    y=f'z_{metric}',
                    data=df,
                    palette = palette,
                    ax=ax
                )
                ax.set_xticks([0,1])
                ax.set_xticklabels(["Losers", "Winners"])
                ax.set_xlabel("")
                ax.set_title(metric.replace("_", " ").title())
                ax.set_ylabel("")

            fig.suptitle("Per-Game Normalized Production: Winners vs Losers", fontsize=14)
            fig.tight_layout(rect=[0, 0, 1, 0.9])

            # --- Embed figure into Tkinter ---
            canvas = FigureCanvasTkAgg(fig, master=parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=False, pady=20)


    def view_milestone_award_stats(self):
        self.clear_content()

        page_frame = tk.Frame(self.content_parent)
        page_frame.pack(fill="both", expand=True)

        # -----------------------------
        # MAP DROPDOWN
        # -----------------------------
        tk.Label(page_frame, text="Select Map:", font=("Arial", 12)).pack(pady=5)
        map_var = tk.StringVar()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT map_id, name FROM maps")
        maps = cursor.fetchall()
        map_lookup = {name: map_id for map_id, name in maps}

        map_dropdown = ttk.Combobox(
            page_frame,
            textvariable=map_var,
            values=list(map_lookup.keys()),
            state="readonly"
        )
        map_dropdown.pack(pady=5)

        # -----------------------------
        # TABLE FRAMES
        # -----------------------------
        milestone_frame = tk.LabelFrame(page_frame, text="Milestones")
        milestone_frame.pack(fill="x", padx=10, pady=10)

        milestone_table = ttk.Treeview(
            milestone_frame,
            columns=("Name", "Times", "Freq", "AvgGen", "FunderWin%"),
            show="headings",
            height=5  # Always show 5 rows
        )
        milestone_table.pack(fill="x")  # Fill horizontally only

        milestone_table.heading("Name", text="Milestone")
        milestone_table.heading("Times", text="Times Funded")
        milestone_table.heading("Freq", text="Funding Frequency")
        milestone_table.heading("AvgGen", text="Avg Generation")
        milestone_table.heading("FunderWin%", text="Funder Win Rate")

        award_frame = tk.LabelFrame(page_frame, text="Awards")
        award_frame.pack(fill="x", padx=10, pady=10)

        award_table = ttk.Treeview(
            award_frame,
            columns=("Name", "Times", "Freq", "FunderWonAward%", "FunderWonGame%", "WinnerWonGame%"),
            show="headings",
            height=5  # Always show 5 rows
        )
        award_table.pack(fill="x")

        award_table.heading("Name", text="Award")
        award_table.heading("Times", text="Times Funded")
        award_table.heading("Freq", text="Funding Frequency")
        award_table.heading("FunderWonAward%", text="Funder Won Award")
        award_table.heading("FunderWonGame%", text="Funder Won Game")
        award_table.heading("WinnerWonGame%", text="Award Winner Won Game")

        # ==========================================================
        # CORE COMPUTATION FUNCTION
        # ==========================================================
        def compute_stats(event=None):
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            selected_map = map_var.get()
            if not selected_map:
                return

            map_id = map_lookup[selected_map]

            milestone_table.delete(*milestone_table.get_children())
            award_table.delete(*award_table.get_children())

            # Map definitions
            map_definitions = {
                1: {"milestones": ["Terraformer", "Mayor", "Gardener", "Builder", "Planner"],
                    "awards": ["Landlord", "Banker", "Scientist", "Thermalist", "Miner"]},
                2: {"milestones": ["Terran", "Landshaper", "Merchant", "Sponsor", "Lobbyist"],
                    "awards": ["Collector", "Innovator", "Constructor", "Manufacturer", "Physicist"]},
                3: {"milestones": ["Agronomist", "Engineer", "Spacefarer", "Geologist", "Farmer"],
                    "awards": ["Traveller", "Landscaper", "Highlander", "Promoter", "Blacksmith"]},
                4: {"milestones": ["Diversifier", "Tactician", "Polar Explorer", "Energizer", "Rim Settler"],
                    "awards": ["Cultivator", "Magnate", "Space Baron", "Excentric", "Contractor"]},
                5: {"milestones": ["Generalist", "Specialist", "Ecologist", "Tycoon", "Legend"],
                    "awards": ["Celebrity", "Industrialist", "Desert Settler", "Estate Dealer", "Benefactor"]},
                6: {"milestones": ["Manager", "Pioneer", "Trader", "Metallurgist", "Researcher"],
                    "awards": ["Suburbian", "Investor", "Botanist", "Incorporator", "Metropolist"]},
                7: {"milestones": ["Planetologist", "Architect", "Coastguard", "Forester", "Fundraiser"],
                    "awards": ["Electrician", "Founder", "Mogul", "Zoologist", "Forecaster"]}
            }

            milestone_list = map_definitions[map_id]["milestones"]
            award_list = map_definitions[map_id]["awards"]

            # Load game data
            cursor.execute("SELECT game_id FROM games WHERE map_id = ?", (map_id,))
            game_ids = [row[0] for row in cursor.fetchall()]
            total_games = len(game_ids)
            if not game_ids:
                return

            placeholder = ",".join("?" * len(game_ids))

            cursor.execute(f"""
                SELECT game_id, milestone_name, funded_by, generation
                FROM funded_milestones
                WHERE game_id IN ({placeholder})
            """, game_ids)
            milestone_rows = cursor.fetchall()

            cursor.execute(f"""
                SELECT game_id, award_name, funded_by
                FROM funded_awards
                WHERE game_id IN ({placeholder})
            """, game_ids)
            award_rows = cursor.fetchall()

            cursor.execute(f"""
                SELECT game_id, player_name, awards, is_winner
                FROM final_scores
                WHERE game_id IN ({placeholder})
            """, game_ids)
            score_rows = cursor.fetchall()

            # Organize score data
            scores_by_game = {}
            for game_id, player, awards, is_winner in score_rows:
                scores_by_game.setdefault(game_id, []).append({
                    "player": player,
                    "awards": [a.strip() for a in awards.split(",")] if awards else [],
                    "is_winner": is_winner
                })

            # Optional row colors
            milestone_colors = {
                "Terraformer": "#e28e45",
                "Mayor": "#aeaeae",
                "Gardener": "#43ac54",
                "Builder": "#a57a4e",
                "Planner": "#678ae2",
                "Terran": "#84d4ff",
                "Landshaper": "#ca9d7c",
                "Merchant": "#f2db69",
                "Sponsor": "#45ffc4",
                "Lobbyist": "#df76ff",
                "Agronomist": "#42c037",
                "Engineer": "#ff4e8c",
                "Spacefarer": "#939393",
                "Geologist": "#ff6a45",
                "Farmer": "#b6ff56",
                "Diversifier": "#ff74d8",
                "Tactician": "#ffa074",
                "Polar Explorer": "#91fbff",
                "Energizer": "#dc91ff",
                "Rim Settler": "#ffbb5c",
                "Generalist": "#9b6f50",
                "Specialist": "#9b6f50",
                "Ecologist": "#5dbc49",
                "Tycoon": "#64e6b6",
                "Legend": "#ff8585",
                "Manager": "#bc8762",
                "Pioneer": "#a0a0a0",
                "Trader": "#8ad2ff",
                "Metallurgist": "#956f47",
                "Researcher": "#eeeeee",
                "Planetologist": "#64e6b6",
                "Architect": "#b8b8b8",
                "Coastguard": "#6aa8ff",
                "Forester": "#5dbc49",
                "Fundraiser": "#fff879"
            }

            award_colors = {
                "Landlord": "#5dbc49",
                "Scientist": "#ffffff",
                "Thermalist": "#eb6060",
                "Miner": "#956f47",
                "Banker": "#e9c835",
                "Collector": "#5dbc49",
                "Innovator": "#fb84ff",
                "Constructor": "#9f9f9f",
                "Manufacturer": "#a55048",
                "Physicist": "#e9c835",
                "Traveller": "#60ffd7",
                "Landscaper": "#ffc675",
                "Highlander": "#6c96ff",
                "Promoter": "#ff695c",
                "Blacksmith": "#9b6f50",
                "Cultivator": "#58e85b",
                "Magnate": "#2c9a2e",
                "Space Baron": "#8b8b8b",
                "Excentric": "#55aaff",
                "Contractor": "#7d563b",
                "Celebrity": "#ffea4f",
                "Industrialist": "#e771ff",
                "Desert Settler": "#ffc85a",
                "Estate Dealer": "#62b6ff",
                "Benefactor": "#ff9564",
                "Suburbian": "#ffa564",
                "Investor": "#60ffd7",
                "Botanist": "#58e85b",
                "Incorporator": "#50c497",
                "Metropolist": "#b8b8b8",
                "Electrician": "#cd58ff",
                "Founder": "#bc8762",
                "Mogul": "#8c6040",
                "Zoologist": "#ccff73",
                "Forecaster": "#ffc97e",
            }

            for milestone_name, color in milestone_colors.items():
                milestone_table.tag_configure(milestone_name, background=color)

            for award_name, color in award_colors.items():
                award_table.tag_configure(award_name, background=color)

            # -----------------------------
            # Populate milestone table
            # -----------------------------
            for milestone in milestone_list:
                entries = [row for row in milestone_rows if row[1] == milestone]
                times = len(entries)
                freq = times / total_games if total_games else 0

                generations = [int(e[3]) for e in entries if e[3] not in (None, "")]
                avg_gen = sum(generations) / len(generations) if generations else 0

                valid_entries = [e for e in entries if e[2] not in (None, "")]
                valid_count = len(valid_entries)
                funder_wins = 0
                for game_id, _, funded_by, _ in valid_entries:
                    for row in scores_by_game.get(game_id, []):
                        if row["player"] == funded_by and row["is_winner"] == 1:
                            funder_wins += 1

                funder_win_rate = (funder_wins / valid_count) if valid_count else 0

                item_id = milestone_table.insert("", "end", values=(
                    milestone, times, f"{freq:.2f}", f"{avg_gen:.2f}", f"{funder_win_rate:.2f}"
                ))

                if milestone in milestone_colors:
                    milestone_table.item(item_id, tags=(milestone,))

            # -----------------------------
            # Populate award table
            # -----------------------------
            for award in award_list:
                entries = [row for row in award_rows if row[1] == award]
                times = len(entries)
                freq = times / total_games if total_games else 0
                valid_entries = [e for e in entries if e[2] not in (None, "")]
                valid_count = len(valid_entries)

                funder_won_award = 0
                funder_won_game = 0
                winner_won_game = 0

                for game_id, _, funded_by in valid_entries:
                    players = scores_by_game.get(game_id, [])
                    funder_row = next((row for row in players if row["player"] == funded_by), None)
                    if funder_row:
                        if award in funder_row["awards"]:
                            funder_won_award += 1
                        if funder_row["is_winner"] == 1:
                            funder_won_game += 1

                games_with_award = set(e[0] for e in entries)
                for game_id in games_with_award:
                    players = scores_by_game.get(game_id, [])
                    award_winner = next((row for row in players if award in row["awards"]), None)
                    if award_winner and award_winner["is_winner"] == 1:
                        winner_won_game += 1

                award_table.insert(
                    "", "end",
                    values=(
                        award,
                        times,
                        f"{freq:.2f}",
                        f"{(funder_won_award/valid_count):.2f}" if valid_count else "x",
                        f"{(funder_won_game/valid_count):.2f}" if valid_count else "x",
                        f"{(winner_won_game/times):.2f}" if times else "x"
                    ),
                    tags=(award,) if award in award_colors else ()
                )

        map_dropdown.bind("<<ComboboxSelected>>", compute_stats)
        conn.close()

        tk.Button(
            page_frame,
            text="Back",
            width=20,
            height=2,
            command=self.map_stats
        ).pack(pady=10)


    def view_tile_heatmap(self):

        import math
        import re

        self.clear_content()

        HEX_SIZE = 32

        TILE_COLORS = {
            "Ocean": (43,108,255),
            "Greenery": (60,176,67),
            "City": (128,128,128),
            "Capital": (255,255,255),
            "Special": (139,90,43)
        }

        # --------------------------------------------------
        # Header
        # --------------------------------------------------

        header = tk.Frame(self.content_parent, bg="black")
        header.pack(fill="x", pady=5)

        tk.Button(
            header,
            text="Back",
            command=self.map_stats
        ).pack(side="left", padx=10)

        tk.Label(
            header,
            text="Tile Placement Heatmap",
            font=("Arial",16),
            bg="black",
            fg="white"
        ).pack(side="left", padx=20)

        # --------------------------------------------------
        # Map selector
        # --------------------------------------------------

        top = tk.Frame(self.content_parent, bg="black")
        top.pack(pady=5)

        tk.Label(top, text="Map", bg="black", fg="white").pack(side="left")

        map_var = tk.StringVar()

        map_menu = ttk.Combobox(top, textvariable=map_var, width=20)
        map_menu.pack(side="left", padx=10)

        # --------------------------------------------------
        # Canvas
        # --------------------------------------------------

        canvas = tk.Canvas(
            self.content_parent,
            width=900,
            height=650,
            bg="black",
            highlightthickness=0
        )

        canvas.pack(fill="both", expand=True, pady=10)

        # --------------------------------------------------
        # Zoom
        # --------------------------------------------------

        def zoom(event):
            factor = 1.1 if event.delta > 0 else 0.9
            canvas.scale("all", event.x, event.y, factor, factor)

        canvas.bind("<MouseWheel>", zoom)

        # --------------------------------------------------
        # Load maps
        # --------------------------------------------------

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        c.execute("SELECT map_id,name,oceans FROM maps ORDER BY map_id")
        maps = c.fetchall()

        conn.close()

        map_lookup = {name:mid for mid,name,_ in maps}
        ocean_lookup = {mid:oceans for mid,_,oceans in maps}

        map_menu["values"] = [m[1] for m in maps]

        # --------------------------------------------------
        # Parse ocean coordinates
        # --------------------------------------------------

        def parse_oceans(ocean_string):

            if not ocean_string:
                return set()

            coords = re.findall(r"\((-?\d+),\s*(-?\d+)\)", ocean_string)

            return {(int(q),int(r)) for q,r in coords}

        # --------------------------------------------------
        # Hex helpers
        # --------------------------------------------------

        def hex_to_pixel(q,r):

            x = HEX_SIZE * math.sqrt(3) * (q + r/2) + 450
            y = HEX_SIZE * 1.5 * r + 320

            return x,y


        def hex_points(x,y):

            pts = []

            for i in range(6):

                ang = math.radians(60*i - 30)

                px = x + HEX_SIZE * math.cos(ang)
                py = y + HEX_SIZE * math.sin(ang)

                pts.extend([px,py])

            return pts


        # --------------------------------------------------
        # Tooltip
        # --------------------------------------------------

        tooltip = tk.Label(
            canvas,
            bg="#222",
            fg="white",
            font=("Arial",9),
            justify="left",
            relief="solid",
            bd=1
        )

        tooltip.place_forget()

        # --------------------------------------------------
        # Draw heatmap
        # --------------------------------------------------

        def draw_map(event=None):

            canvas.delete("all")

            hex_lookup = {}
            tile_counts = {}

            map_name = map_var.get()

            if map_name == "":
                return

            map_id = map_lookup[map_name]

            radius = 5 if map_id == 2 else 4

            ocean_hexes = parse_oceans(ocean_lookup.get(map_id))

            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()

            # games that actually have tile data
            c.execute("""
            SELECT DISTINCT t.game_number
            FROM tiles t
            JOIN games g ON t.game_number = g.game_number
            WHERE g.map_id=?
            """,(map_id,))

            games = [x[0] for x in c.fetchall()]
            total_games = len(games)

            # tile placements
            c.execute("""
            SELECT t.q,t.r,t.tile_type
            FROM tiles t
            JOIN games g ON t.game_number = g.game_number
            WHERE g.map_id=?
            """,(map_id,))

            rows = c.fetchall()

            conn.close()

            # count tiles per hex
            for q,r,tile in rows:

                key = (q,r)

                if key not in tile_counts:
                    tile_counts[key] = {}

                tile_counts[key][tile] = tile_counts[key].get(tile,0) + 1

            ocean_border_positions = []

            # --------------------------------------------------
            # draw board
            # --------------------------------------------------

            for q in range(-radius, radius+1):

                r1 = max(-radius, -q-radius)
                r2 = min(radius, -q+radius)

                for r in range(r1, r2+1):

                    x,y = hex_to_pixel(q,r)

                    counts = tile_counts.get((q,r),{})

                    r_val,g_val,b_val = 0,0,0

                    if total_games > 0:

                        for tile,count in counts.items():

                            if tile not in TILE_COLORS:
                                continue

                            weight = count / total_games

                            tr,tg,tb = TILE_COLORS[tile]

                            r_val += tr * weight
                            g_val += tg * weight
                            b_val += tb * weight

                    color = "#%02x%02x%02x" % (
                        int(r_val),
                        int(g_val),
                        int(b_val)
                    )

                    poly = canvas.create_polygon(
                        hex_points(x,y),
                        fill=color,
                        outline="white",
                        width=2
                    )

                    hex_lookup[poly] = (q,r)

                    if (q,r) in ocean_hexes:
                        ocean_border_positions.append((x,y))

            # --------------------------------------------------
            # draw ocean borders on top
            # --------------------------------------------------

            for x,y in ocean_border_positions:

                canvas.create_polygon(
                    hex_points(x,y),
                    fill="",
                    outline="#005fa8",
                    width=5
                )

            # --------------------------------------------------
            # Hover detection
            # --------------------------------------------------

            def hover(event):

                item = canvas.find_closest(event.x,event.y)

                if not item:
                    tooltip.place_forget()
                    return

                item = item[0]

                if item not in hex_lookup:
                    tooltip.place_forget()
                    return

                q,r = hex_lookup[item]

                counts = tile_counts.get((q,r),{})

                if not counts:
                    tooltip.place_forget()
                    return

                lines = []

                for tile,count in counts.items():

                    pct = 100 * count / total_games if total_games else 0

                    lines.append(f"{tile}: {pct:.1f}%")

                tooltip.config(text="\n".join(lines))

                tooltip.place(x=event.x+15, y=event.y+15)

            canvas.bind("<Motion>", hover)

        map_menu.bind("<<ComboboxSelected>>", draw_map)

    def view_tile_timing_heatmap(self):

        import math
        import re
        import matplotlib.cm as cm
        import matplotlib.colors as mcolors

        self.clear_content()

        # --------------------------------------------------
        # Header
        # --------------------------------------------------

        header = tk.Frame(self.content_parent, bg="black")
        header.pack(fill="x", pady=5)

        tk.Button(
            header,
            text="Back",
            command=self.map_stats
        ).pack(side="left", padx=10)

        tk.Label(
            header,
            text="Tile Timing Heatmap (Viridis)",
            font=("Arial",16),
            bg="black",
            fg="white"
        ).pack(side="left", padx=20)

        # --------------------------------------------------
        # Map selector
        # --------------------------------------------------

        top = tk.Frame(self.content_parent, bg="black")
        top.pack(pady=5)

        tk.Label(top, text="Map", bg="black", fg="white").pack(side="left")

        map_var = tk.StringVar()

        map_menu = ttk.Combobox(top, textvariable=map_var, width=20)
        map_menu.pack(side="left", padx=10)

        # --------------------------------------------------
        # Canvas
        # --------------------------------------------------

        canvas = tk.Canvas(
            self.content_parent,
            bg="#1e1e1e",
            highlightthickness=0
        )
        canvas.pack(fill="both", expand=True, pady=10)

        # --------------------------------------------------
        # Load maps
        # --------------------------------------------------

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()

        c.execute("SELECT map_id,name,oceans FROM maps ORDER BY map_id")
        maps = c.fetchall()

        conn.close()

        map_lookup = {name:mid for mid,name,_ in maps}
        ocean_lookup = {mid:oceans for mid,_,oceans in maps}

        map_menu["values"] = [m[1] for m in maps]

        # --------------------------------------------------
        # Parse ocean coordinates
        # --------------------------------------------------

        def parse_oceans(ocean_string):

            if not ocean_string:
                return set()

            coords = re.findall(r"\((-?\d+),\s*(-?\d+)\)", ocean_string)
            return {(int(q),int(r)) for q,r in coords}

        # --------------------------------------------------
        # Hex helpers
        # --------------------------------------------------

        def hex_to_pixel(q, r, cx, cy, size):
            x = size * math.sqrt(3) * (q + r/2) + cx
            y = size * 1.5 * r + cy
            return x, y

        def hex_points(x, y, size):
            pts = []
            for i in range(6):
                ang = math.radians(60*i - 30)
                pts.extend([
                    x + size * math.cos(ang),
                    y + size * math.sin(ang)
                ])
            return pts

        # --------------------------------------------------
        # Tooltip
        # --------------------------------------------------

        tooltip = tk.Label(
            canvas,
            bg="#222",
            fg="white",
            font=("Arial",9),
            justify="left",
            relief="solid",
            bd=1
        )
        tooltip.place_forget()

        # --------------------------------------------------
        # Draw heatmap
        # --------------------------------------------------

        def draw_map(event=None):

            canvas.delete("all")

            map_name = map_var.get()
            if not map_name:
                return

            map_id = map_lookup[map_name]
            radius = 5 if map_id == 2 else 4

            ocean_hexes = parse_oceans(ocean_lookup.get(map_id))

            # --------------------------------------------------
            # Get ONLY valid games
            # --------------------------------------------------

            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()

            c.execute("""
            SELECT DISTINCT game_number, final_generation
            FROM games
            WHERE map_id=?
            AND game_number IN (
                SELECT DISTINCT game_number FROM tiles_generations
            )
            """, (map_id,))

            game_data = c.fetchall()
            conn.close()

            if not game_data:
                return

            # --------------------------------------------------
            # Collect timing data (FIRST OCCURRENCE ONLY)
            # --------------------------------------------------

            timing_data = {}

            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()

            for game_number, final_gen in game_data:

                final_gen = final_gen or 0
                denom = final_gen + 1  # include final board

                # --- get first occurrence per tile (exclude Nomad) ---
                c.execute("""
                SELECT q, r, generation
                FROM tiles_generations
                WHERE game_number=? AND tile_type != 'Nomad'
                """, (game_number,))

                first_seen = {}

                for q, r, gen in c.fetchall():
                    key = (q, r)
                    if key not in first_seen or gen < first_seen[key]:
                        first_seen[key] = gen

                # --- add Nomad's first position only ---
                c.execute("""
                SELECT q, r, MIN(generation)
                FROM tiles_generations
                WHERE game_number=? AND tile_type='Nomad'
                GROUP BY game_number
                """, (game_number,))
                nomad_row = c.fetchone()
                if nomad_row and nomad_row[0] is not None:
                    nq, nr, ngen = nomad_row
                    key = (nq, nr)
                    if key not in first_seen or ngen < first_seen[key]:
                        first_seen[key] = ngen

                # add first placements
                for (q, r), gen in first_seen.items():
                    pct = gen / denom
                    timing_data.setdefault((q,r), []).append(pct)

                # --- final board = 100% ---
                c.execute("""
                SELECT q, r
                FROM tiles
                WHERE game_number=?
                """, (game_number,))

                for q, r in c.fetchall():
                    if (q, r) not in first_seen:
                        timing_data.setdefault((q,r), []).append(1.0)

            conn.close()

            # --------------------------------------------------
            # Viridis colormap (INVERTED)
            # --------------------------------------------------

            cmap = cm.get_cmap("viridis")

            def to_hex(val):
                rgba = cmap(val)
                return mcolors.to_hex(rgba)

            # --------------------------------------------------
            # Auto scaling
            # --------------------------------------------------

            canvas.update_idletasks()

            w = canvas.winfo_width()
            h = canvas.winfo_height()

            size = min(w, h) / (radius * 4)
            cx, cy = w / 2, h / 2

            hex_lookup = {}

            # --------------------------------------------------
            # Draw board
            # --------------------------------------------------

            for q in range(-radius, radius+1):

                r1 = max(-radius, -q-radius)
                r2 = min(radius, -q+radius)

                for r in range(r1, r2+1):

                    x,y = hex_to_pixel(q,r,cx,cy,size)

                    vals = timing_data.get((q,r), [])

                    avg = sum(vals)/len(vals) if vals else 0

                    # invert so early = yellow
                    color = to_hex(1 - avg)

                    tag = f"hex_{q}_{r}"

                    canvas.create_polygon(
                        hex_points(x,y,size),
                        fill=color,
                        outline="white",
                        width=2,
                        tags=(tag,)
                    )

                    hex_lookup[tag] = (q,r,vals)

            # --------------------------------------------------
            # Ocean borders (thicker + hover enabled)
            # --------------------------------------------------

            for (q,r) in ocean_hexes:

                x,y = hex_to_pixel(q,r,cx,cy,size)

                tag = f"hex_{q}_{r}"  # SAME TAG as base hex

                canvas.create_polygon(
                    hex_points(x,y,size),
                    fill="",
                    outline="#005fa8",
                    width=5,  # thicker than normal (was 3)
                    tags=(tag,)  # 🔥 THIS FIXES HOVER
                )

            # --------------------------------------------------
            # Hover (works for oceans now)
            # --------------------------------------------------

            def on_hover(event):

                item = canvas.find_withtag("current")
                if not item:
                    tooltip.place_forget()
                    return

                tags = canvas.gettags(item[0])
                if not tags:
                    tooltip.place_forget()
                    return

                tag = tags[0]

                if tag not in hex_lookup:
                    tooltip.place_forget()
                    return

                q,r,vals = hex_lookup[tag]

                if not vals:
                    tooltip.place_forget()
                    return

                avg = sum(vals)/len(vals) * 100

                tooltip.config(
                    text=f"({q},{r})\nAvg timing: {avg:.1f}%"
                )

                tooltip.place(x=event.x+15, y=event.y+15)

            def on_leave(event):
                tooltip.place_forget()

            for tag in hex_lookup:
                canvas.tag_bind(tag, "<Motion>", on_hover)

            canvas.bind("<Leave>", on_leave)

        map_menu.bind("<<ComboboxSelected>>", draw_map)

    def view_tags(self, game_num, origin):

        self.clear_content()

        tag_names = [
            "building", "space", "city", "power", "plant", "microbe",
            "animal", "science", "earth", "jovian", "venus", "wild"
        ]

        # --- Helpers ---
        def is_tag(val):
            try:
                return val is not None and int(val) > 0
            except:
                return False

        def parse_tags(tag_string):
            if not tag_string:
                return []
            return [t.strip().lower() for t in tag_string.split(",")]

        # --------------------------------------------------
        # Connect
        # --------------------------------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # --------------------------------------------------
        # Get game_id
        # --------------------------------------------------
        cursor.execute("""
            SELECT game_id
            FROM games
            WHERE game_number = ?
        """, (game_num,))
        game_id = cursor.fetchone()[0]

        # --------------------------------------------------
        # Get player info (color + corp + preludes)
        # --------------------------------------------------
        cursor.execute("""
            SELECT name, color, corporation, prelude1, prelude2, prelude3
            FROM players_games
            WHERE game_id = ?
        """, (game_id,))

        player_info = {}
        for name, color, corp, p1, p2, p3 in cursor.fetchall():
            player_info[name] = {
                "color": color,
                "corp": corp,
                "preludes": [p1, p2, p3]
            }

        # --------------------------------------------------
        # Get corp tags
        # --------------------------------------------------
        cursor.execute("SELECT name, tags FROM corporations")
        corp_tags_map = {name: tags for name, tags in cursor.fetchall()}

        # --------------------------------------------------
        # Get prelude tags
        # --------------------------------------------------
        cursor.execute("SELECT name, tags FROM preludes")
        prelude_tags_map = {name: tags for name, tags in cursor.fetchall()}

        # --------------------------------------------------
        # Get played cards
        # --------------------------------------------------
        cursor.execute("""
            SELECT pc.player,
                c.building, c.space, c.city, c.power, c.plant,
                c.microbe, c.animal, c.science, c.earth,
                c.jovian, c.venus, c.wild
            FROM players_cards pc
            JOIN cards c ON pc.card = c.name
            WHERE pc.game_number = ?
        """, (game_num,))

        results = cursor.fetchall()
        conn.close()

        # --------------------------------------------------
        # Players
        # --------------------------------------------------
        players = sorted(player_info.keys())

        # --------------------------------------------------
        # Initialize counts
        # --------------------------------------------------
        player_counts = {
            player: {tag: 0 for tag in tag_names}
            for player in players
        }

        # --------------------------------------------------
        # Add played card tags
        # --------------------------------------------------
        for row in results:
            player = row[0]
            tag_values = row[1:]

            for tag, val in zip(tag_names, tag_values):
                if is_tag(val):
                    player_counts[player][tag] += 1

        # --------------------------------------------------
        # Add corporation tags
        # --------------------------------------------------
        for player, info in player_info.items():
            corp = info["corp"]
            tags = parse_tags(corp_tags_map.get(corp, ""))

            for tag in tags:
                if tag in player_counts[player]:
                    player_counts[player][tag] += 1

        # --------------------------------------------------
        # Add prelude tags
        # --------------------------------------------------
        for player, info in player_info.items():
            for prelude in info["preludes"]:
                if not prelude:
                    continue

                tags = parse_tags(prelude_tags_map.get(prelude, ""))

                for tag in tags:
                    if tag in player_counts[player]:
                        player_counts[player][tag] += 1

        # --------------------------------------------------
        # Convert to array
        # --------------------------------------------------
        vals = np.array([
            [player_counts[player][tag] for tag in tag_names]
            for player in players
        ])

        # --------------------------------------------------
        # Resolve colors
        # --------------------------------------------------
        # --------------------------------------------------
        # Resolve colors (FIXED)
        # --------------------------------------------------
        COLOR_MAP = {
            "red": "#d62728",
            "blue": "#1f77b4",
            "green": "#2ca02c",
            "yellow": "#ffcc00",
            "black": "#000000",
            "white": "#dddddd",
            "orange": "#ff7f0e",
            "purple": "#9467bd"
        }

        resolved_colors = []

        for player in players:
            raw_color = player_info[player]["color"]

            if raw_color:
                key = raw_color.strip().lower()

                if key in COLOR_MAP:
                    resolved_colors.append(COLOR_MAP[key])
                    continue

                # fallback: try raw value (in case it's already hex)
                try:
                    mcolors.to_rgba(raw_color)
                    resolved_colors.append(raw_color)
                    continue
                except:
                    pass

            # final fallback
            resolved_colors.append("#888888")

        # --------------------------------------------------
        # Plot
        # --------------------------------------------------
        x = np.arange(len(tag_names))

        fig, ax = plt.subplots(figsize=(9, 5))

        bottom = np.zeros(len(tag_names))

        for i, player in enumerate(players):
            ax.bar(
                x,
                vals[i],
                bottom=bottom,
                label=player,
                color=resolved_colors[i]
            )
            bottom += vals[i]

        # --------------------------------------------------
        # Formatting
        # --------------------------------------------------
        ax.set_xticks(x)
        ax.set_xticklabels(tag_names, rotation=45, ha="right")
        ax.set_ylabel("Number of Tags")
        ax.set_title(f"Tags Played \nGame {game_num}")
        ax.legend(title="Player")

        plt.tight_layout()

        plot_frame = tk.Frame(self.content_parent, bg="black")
        plot_frame.pack()

        canvas = FigureCanvasTkAgg(fig, master=plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack()

        tk.Button(
            self.content_parent,
            text="Back",
            command=lambda: self.view_single_game(game_num, origin)
        ).pack(pady=20)

    def view_slowest_players(self):
        self.clear_content()

        # -------------------------------
        # Header
        # -------------------------------
        tk.Label(
            self.content_parent,
            text="Slowest Players Leaderboard",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        frame = tk.Frame(self.content_parent)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("Name", "Impact", "Std Dev", "Games")

        tree = ttk.Treeview(frame, columns=columns, show="headings")

        for col in columns:
            tree.heading(col, text=col)

        tree.column("Name", anchor="center", width=180)
        tree.column("Impact", anchor="center", width=120)
        tree.column("Std Dev", anchor="center", width=120)
        tree.column("Games", anchor="center", width=100)

        tree.pack(fill="both", expand=True)

        # --------------------------------------------------
        # DB Fetch
        # --------------------------------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Get game info
        cursor.execute("""
            SELECT game_id, num_players, final_generation,
                start_time, expansions
            FROM games
        """)
        games = cursor.fetchall()

        # Get end times (last generation)
        cursor.execute("""
            SELECT game_id, MAX(gen_number), end_time
            FROM generations
            GROUP BY game_id
        """)
        gen_end_times = {row[0]: row[2] for row in cursor.fetchall()}

        # --------------------------------------------------
        # Helpers
        # --------------------------------------------------
        def parse_time(t):
            return self._parse_time_flexible(t)

        def parse_expansions(exp_str):
            if not exp_str:
                return set()
            return set(e.strip() for e in exp_str.split(","))

        # --------------------------------------------------
        # Build dataset
        # --------------------------------------------------
        X = []
        y = []
        game_ids = []

        for game_id, players, gens, start_time, exp_str in games:
            if game_id not in gen_end_times:
                continue

            end_time = gen_end_times[game_id]

            t0 = parse_time(start_time)
            t1 = parse_time(end_time)

            if not t0 or not t1:
                continue

            duration = (t1 - t0).total_seconds() / 60  # minutes

            try:
                players = int(players)
                gens = int(gens)
            except:
                continue

            if players <= 0 or gens <= 0 or duration <= 0:
                continue

            exp_set = parse_expansions(exp_str)

            row = [
                gens,

                int(players == 2),
                int(players == 3),
                int(players == 4),
                int(players == 5),

                int("Colonies" in exp_set),
                int("Turmoil" in exp_set),
                int("Venus Next" in exp_set),
            ]

            X.append(row)
            y.append(duration)
            game_ids.append(game_id)

        X = np.array(X)
        y = np.array(y)

        # -------------------------------
        # Safety check
        # -------------------------------
        if len(X) < 2:
            tk.Label(
                self.content_parent,
                text="Not enough valid game data.",
                bg="black",
                fg="white"
            ).pack(pady=20)
            return

        # --------------------------------------------------
        # Fit model
        # --------------------------------------------------
        model = LinearRegression().fit(X, y)

        predictions = model.predict(X)
        residuals = y - predictions

        game_residual = dict(zip(game_ids, residuals))

        # --------------------------------------------------
        # Players per game
        # --------------------------------------------------
        cursor.execute("""
            SELECT game_id, name
            FROM players_games
        """)
        rows = cursor.fetchall()
        conn.close()

        player_vals = defaultdict(list)
        game_player_counts = defaultdict(int)

        for gid, _ in rows:
            game_player_counts[gid] += 1

        # --------------------------------------------------
        # Assign residuals
        # --------------------------------------------------
        for gid, player in rows:
            if gid not in game_residual:
                continue

            residual = game_residual[gid]
            n = game_player_counts[gid]

            val = residual / n
            player_vals[player].append(val)

        # --------------------------------------------------
        # Aggregate
        # --------------------------------------------------
        results = []

        for player, vals in player_vals.items():
            if len(vals) < 2:
                continue

            avg = float(np.mean(vals))
            std = float(np.std(vals))
            n = len(vals)

            results.append((player, avg, std, n))

        results.sort(key=lambda x: x[1], reverse=True)

        # --------------------------------------------------
        # Insert rows
        # --------------------------------------------------
        for name, impact, std, n in results:
            tree.insert("", tk.END, values=(
                name,
                f"{impact:.2f}",
                f"{std:.2f}",
                n
            ))

        # -------------------------------
        # Back Button
        # -------------------------------
        tk.Button(
            self.content_parent,
            text="Back",
            command=self.timing_stats
        ).pack(pady=10)

    def view_card_stats(self):
        import os
        import sqlite3
        import tkinter as tk
        from tkinter import ttk

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(BASE_DIR, "terraforming_mars.db")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # ------------------------------------------
        # Query stats
        # ------------------------------------------
        cursor.execute("""
            WITH card_data AS (
                SELECT 
                    pc.card,
                    pc.player,
                    pc.generation,
                    g.winner,
                    g.final_generation,
                    CASE 
                        WHEN pc.generation IS NOT NULL AND g.final_generation > 0
                        THEN 100.0 * pc.generation / g.final_generation
                        ELSE NULL
                    END AS timing_pct
                FROM players_cards pc
                JOIN games g 
                    ON pc.game_number = g.game_number
            )
            SELECT
                card,
                COUNT(*) AS times_played,
                ROUND(AVG(timing_pct), 1) AS avg_timing,
                SUM(CASE WHEN player = winner THEN 1 ELSE 0 END) AS wins,
                ROUND(
                    100.0 * SUM(CASE WHEN player = winner THEN 1 ELSE 0 END) 
                    / COUNT(*),
                    1
                ) AS win_rate
            FROM card_data
            GROUP BY card
        """)

        rows = cursor.fetchall()

        # ------------------------------------------
        # Get card types for coloring
        # ------------------------------------------
        cursor.execute("""
            SELECT name, type
            FROM cards
            WHERE name IS NOT NULL
        """)
        card_types = dict(cursor.fetchall())

        conn.close()

        # ------------------------------------------
        # Color mapping
        # ------------------------------------------
        COLOR_MAP = {
            "Automated": "#80e48a",
            "Action/Effect": "#6fcded",
            "Event": "#fb9696"
        }

        row_colors = {}
        for card_name, card_type in card_types.items():
            if card_type in COLOR_MAP:
                row_colors[card_name] = COLOR_MAP[card_type]

        # ------------------------------------------
        # UI Setup
        # ------------------------------------------
        self.clear_content()

        tk.Label(
            self.content_parent,
            text="Card Stats",
            font=("Arial", 16),
            bg="black",
            fg="white"
        ).pack(pady=10)

        columns = ("Card Name", "Times Played", "Avg Play Timing (%)", "Wins", "Win Rate (%)")

        tree = ttk.Treeview(
            self.content_parent,
            columns=columns,
            show="headings",
            height=min(20, len(rows))
        )

        # ------------------------------------------
        # Sorting logic
        # ------------------------------------------
        sort_state = {col: False for col in columns}

        def sort_by_column(col):
            data = []

            for child in tree.get_children(''):
                value = tree.set(child, col)

                # Normalize value
                if value in (None, "", "None"):
                    sort_value = float('inf')  # push empty values to bottom
                else:
                    # Try numeric conversion for ALL numeric columns
                    try:
                        sort_value = float(value)
                    except:
                        sort_value = value.lower()  # fallback for strings

                data.append((sort_value, child))

            data.sort(reverse=sort_state[col])

            for index, (val, child) in enumerate(data):
                tree.move(child, '', index)

            sort_state[col] = not sort_state[col]

        # ------------------------------------------
        # Configure columns + headings
        # ------------------------------------------
        for col in columns:
            tree.heading(col, text=col, command=lambda c=col: sort_by_column(c))
            tree.column(col, width=140, anchor="center")

        # ------------------------------------------
        # Insert rows
        # ------------------------------------------
        for row in rows:
            card_name = row[0]

            tags = ()
            if card_name in row_colors:
                tag_name = f"color_{card_name}"
                tree.tag_configure(tag_name, background=row_colors[card_name])
                tags = (tag_name,)

            tree.insert("", "end", values=row, tags=tags)

        tree.pack(fill="both", expand=True, padx=20, pady=10)

        # ------------------------------------------
        # Row click (double click)
        # ------------------------------------------
        def on_row_click(event):
            item = tree.identify_row(event.y)
            if item:
                row_values = tree.item(item, "values")
                if hasattr(self, "view_card_detail"):
                    self.view_card_detail(row_values)

        tree.bind("<Double-1>", on_row_click)

        # ------------------------------------------
        # Back button → card_stats
        # ------------------------------------------
        tk.Button(
            self.content_parent,
            text="Back",
            width=20,
            height=2,
            command=self.card_stats
        ).pack(pady=15)

    def view_card_detail(self, row_values):
        # Placeholder for future implementation
        pass

    def view_card_timing_histogram(self):
        self.clear_content()

        # -----------------------------
        # Fetch data INCLUDING game_id
        # -----------------------------
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT pc.game_number, c.name, pc.generation
            FROM players_cards pc
            JOIN cards c ON pc.card = c.name
            WHERE pc.generation IS NOT NULL
        """)

        rows = cursor.fetchall()
        conn.close()

        # -----------------------------
        # Compute max generation per game
        # -----------------------------
        game_max_gen = {}
        for game_id, _, gen in rows:
            game_max_gen[game_id] = max(game_max_gen.get(game_id, 0), gen)

        # -----------------------------
        # Group card timings as percentages
        # -----------------------------
        card_timings = {}

        for game_id, card_name, gen in rows:
            max_gen = game_max_gen.get(game_id, 1)
            percent = ((gen - 1) / (max_gen - 1)) * 100.0

            card_timings.setdefault(card_name, []).append(percent)

        # -----------------------------
        # Sort cards by average timing
        # -----------------------------
        sorted_cards = sorted(
            card_timings.items(),
            key=lambda x: np.mean(x[1]) if len(x[1]) > 0 else float('inf')
        )
        sorted_cards = list(reversed(sorted_cards))

        # -----------------------------
        # Create figure
        # -----------------------------
        fig, ax = plt.subplots(figsize=(10, 16))

        cmap = plt.get_cmap("plasma")

        row_height = 16.0
        row_gap = 4.0
        scale = 16.0

        spacing = row_height + row_gap
        y_offset = 0

        bins = np.linspace(0, 100, 21)

        for i, (card_name, timings) in enumerate(sorted_cards):
            if len(timings) < 2:
                continue

            x = np.array(timings, dtype=float)

            # Histogram (no density normalization)
            hist, bin_edges = np.histogram(x, bins=bins)

            # Normalize shape per card
            if hist.max() > 0:
                hist = hist / hist.max()

            hist = hist * scale

            bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
            color = cmap(i % cmap.N)

            ax.fill_between(
                bin_centers,
                y_offset,
                hist + y_offset,
                alpha=0.7,
                color=color
            )

            ax.text(
                -2,
                y_offset,
                card_name,
                va="center",
                ha="right",
                fontsize=8,
                color=color
            )

            y_offset += spacing

        # -----------------------------
        # Axes
        # -----------------------------
        ax.set_xlim(0, 100)
        ax.set_xlabel("Game Progress (%)")
        ax.set_yticks([])
        ax.set_title("Card Timing Distribution (% of Game Progress)")

        ax.set_xticks(np.arange(0, 101, 10))
        ax.grid(axis='x', linestyle='--', alpha=0.3)

        ax.set_ylim(-spacing, y_offset + spacing)

        plt.tight_layout()

        # -----------------------------
        # Tkinter scroll container
        # -----------------------------
        container = tk.Frame(self.content_parent)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)

        scroll_frame = tk.Frame(canvas)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        chart_canvas = FigureCanvasTkAgg(fig, master=scroll_frame)
        chart_canvas.draw()
        chart_canvas.get_tk_widget().pack(fill="both", expand=True)

        tk.Button(
            scroll_frame,
            text="Back",
            width=20,
            command=self.card_stats
        ).pack(pady=15)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _on_mousewheel)
        scroll_frame.bind("<MouseWheel>", _on_mousewheel)
        chart_canvas.get_tk_widget().bind("<MouseWheel>", _on_mousewheel)

    
if __name__ == "__main__":
    root = tk.Tk()
    app = GameViewerApp(root)
    root.mainloop()
