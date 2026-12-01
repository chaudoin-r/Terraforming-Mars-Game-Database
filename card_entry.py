import tkinter as tk
from tkinter import ttk
import sqlite3
from collections import defaultdict

DB_NAME = r"C:\Users\rmcot\Documents\Terraforming Mars\terraforming_mars.db"

# --------------------------------------------------
# Autocomplete Combobox
# --------------------------------------------------
class AutocompleteCombobox(ttk.Combobox):

    def set_completion_list(self, completion_list):
        self._completion_list = sorted(completion_list, key=str.lower)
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
class CardEntryApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Card Entry Tool")
        self.root.geometry("1000x700")

        self.cards_by_type = {}
        self.card_counts = {}
        self.players = []
        self.generations = []
        self.current_gen_index = 0
        self.entries = []

        self.build_ui()

    # --------------------------------------------------
    # UI SETUP
    # --------------------------------------------------
    def build_ui(self):
        top = tk.Frame(self.root)
        top.pack(fill="x", pady=10)

        tk.Label(top, text="Game:").pack(side="left")

        self.game_var = tk.StringVar()
        self.game_menu = ttk.Combobox(top, textvariable=self.game_var, width=10)
        self.game_menu.pack(side="left", padx=5)

        self.load_games()

        tk.Button(top, text="Load", command=self.load_game).pack(side="left", padx=5)

        tk.Button(top, text="<", command=self.prev_generation).pack(side="right")
        tk.Button(top, text=">", command=self.next_generation).pack(side="right")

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

        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    # --------------------------------------------------
    # LOAD GAMES
    # --------------------------------------------------
    def load_games(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT game_number FROM games ORDER BY game_number DESC")
        games = [str(r[0]) for r in cursor.fetchall()]

        conn.close()

        self.game_menu["values"] = games

    # --------------------------------------------------
    # GET game_id + expansions
    # --------------------------------------------------
    def get_game_info(self, game_number):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT game_id, expansions
            FROM games
            WHERE game_number = ?
        """, (game_number,))

        result = cursor.fetchone()
        conn.close()

        if not result:
            return None, []

        game_id, expansions = result

        if not expansions:
            return game_id, []

        return game_id, [e.strip() for e in expansions.split(",")]

    # --------------------------------------------------
    # LOAD CARDS (FILTERED)
    # --------------------------------------------------
    def load_cards_by_type(self, expansions):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Normalize expansions
        normalized = [e.strip().lower() for e in expansions]

        conditions = []
        params = []

        # ✅ ALWAYS include Base + Corp Era
        conditions.append("(LOWER(expansion) LIKE ? OR LOWER(expansion) LIKE ?)")
        params.extend(["%base%", "%corp mode%"])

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

    # --------------------------------------------------
    # GENERATION CARD COUNTS
    # --------------------------------------------------
    def get_generation_card_counts(self, game_id):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name, gen_num, red_cards, green_cards, blue_cards
            FROM players_generations
            WHERE game_id = ?
            ORDER BY name, gen_num
        """, (game_id,))

        rows = cursor.fetchall()
        conn.close()

        data = defaultdict(dict)

        for name, gen, red, green, blue in rows:
            data[name][gen] = {
                "red": red,
                "green": green,
                "blue": blue
            }

        result = defaultdict(dict)

        for player, gens in data.items():
            prev = {"red": 0, "green": 0, "blue": 0}

            for gen in sorted(gens.keys()):
                curr = gens[gen]

                result[player][gen] = {
                    "Event": curr["red"] - prev["red"],
                    "Automated": curr["green"] - prev["green"],
                    "Action/Effect": curr["blue"] - prev["blue"]
                }

                prev = curr

        return result

    # --------------------------------------------------
    # LOAD GAME
    # --------------------------------------------------
    def load_game(self):
        game_number = int(self.game_var.get())

        self.game_id, expansions = self.get_game_info(game_number)

        if self.game_id is None:
            print("Game not found.")
            return

        self.load_cards_by_type(expansions)
        self.card_counts = self.get_generation_card_counts(self.game_id)

        self.players = list(self.card_counts.keys())
        self.generations = sorted({
            g for p in self.card_counts.values() for g in p.keys()
        })

        if not self.generations:
            print("No generation data found.")
            return

        self.current_gen_index = 0
        self.render_generation()

    # --------------------------------------------------
    # RENDER UI
    # --------------------------------------------------
    def render_generation(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()

        gen = self.generations[self.current_gen_index]
        self.gen_label.config(text=f"Generation {gen}")

        self.entries = []

        for player in self.players:
            pf = tk.LabelFrame(self.scroll_frame, text=player)
            pf.pack(fill="x", padx=10, pady=5)

            counts = self.card_counts[player].get(gen, {})

            for card_type in ["Automated", "Action/Effect", "Event"]:
                count = counts.get(card_type, 0)

                if count <= 0:
                    continue

                tk.Label(pf, text=card_type).pack(anchor="w")

                for _ in range(count):
                    var = tk.StringVar()

                    cb = AutocompleteCombobox(pf, textvariable=var)
                    cb.set_completion_list(self.cards_by_type[card_type])
                    cb.pack(fill="x", padx=20, pady=2)

                    self.entries.append((player, var))

    # --------------------------------------------------
    # AUTOSAVE
    # --------------------------------------------------
    def save_current_generation(self):
        if not self.entries:
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        game_number = int(self.game_var.get())
        gen = self.generations[self.current_gen_index]

        cursor.execute("""
            DELETE FROM players_cards
            WHERE game_number = ? AND generation = ?
        """, (game_number, gen))

        for player, var in self.entries:
            card = var.get().strip()

            if not card:
                continue

            cursor.execute("""
                INSERT INTO players_cards (game_number, player, card, generation)
                VALUES (?, ?, ?, ?)
            """, (game_number, player, card, gen))

        conn.commit()
        conn.close()

        print(f"Autosaved Gen {gen}")

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------
    def next_generation(self):
        if self.current_gen_index < len(self.generations) - 1:
            self.save_current_generation()
            self.current_gen_index += 1
            self.render_generation()

    def prev_generation(self):
        if self.current_gen_index > 0:
            self.save_current_generation()
            self.current_gen_index -= 1
            self.render_generation()


# --------------------------------------------------
# RUN
# --------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = CardEntryApp(root)
    root.mainloop()