import tkinter as tk
from tkinter import ttk, messagebox
from database import get_connection
import sqlite3
import os
from end_button_utils import update_end_button

DB_PATH = os.path.join(os.path.dirname(__file__), "terraforming_mars.db")


# -----------------------------
# Fund Milestone Window
# -----------------------------
def fund_milestone_window(parent, game_id, refresh_callback, default_generation=None):
    window = tk.Toplevel(parent)
    window.title("Fund Milestone")
    window.geometry("300x200")

    tk.Label(window, text="Select Milestone:").pack(pady=5)
    milestone_var = tk.StringVar()

    # Fetch milestone names
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name FROM milestones 
        WHERE map_id = (SELECT map_id FROM games WHERE game_id = ?)
    """, (game_id,))
    milestone_names = [row[0] for row in cursor.fetchall()]
    conn.close()

    ttk.Combobox(window, textvariable=milestone_var, values=milestone_names, state="readonly").pack()

    tk.Label(window, text="Select Player:").pack(pady=5)
    player_var = tk.StringVar()
    cursor = get_connection().cursor()
    cursor.execute("SELECT name FROM players_games WHERE game_id=?", (game_id,))
    player_names = [row[0] for row in cursor.fetchall()]
    cursor.connection.close()
    ttk.Combobox(window, textvariable=player_var, values=player_names, state="readonly").pack()

    tk.Label(window, text="Generation:").pack(pady=5)
    gen_var = tk.IntVar(value=default_generation if default_generation is not None else 1)
    tk.Entry(window, textvariable=gen_var).pack()

    def submit():
        if not milestone_var.get() or not player_var.get() or not gen_var.get():
            messagebox.showerror("Error", "All fields required")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO funded_milestones (game_id, milestone_name, funded_by, generation)
            VALUES (?, ?, ?, ?)
        """, (game_id, milestone_var.get(), player_var.get(), gen_var.get()))
        conn.commit()
        conn.close()
        refresh_callback()
        window.destroy()

    tk.Button(window, text="Submit", command=submit).pack(pady=10)


# -----------------------------
# Fund Award Window
# -----------------------------
def fund_award_window(parent, game_id, refresh_callback, default_generation=None):
    window = tk.Toplevel(parent)
    window.title("Fund Award")
    window.geometry("300x200")

    tk.Label(window, text="Select Award:").pack(pady=5)
    award_var = tk.StringVar()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name FROM awards 
        WHERE map_id = (SELECT map_id FROM games WHERE game_id = ?)
    """, (game_id,))
    award_names = [row[0] for row in cursor.fetchall()]
    conn.close()

    ttk.Combobox(window, textvariable=award_var, values=award_names, state="readonly").pack()

    tk.Label(window, text="Select Player:").pack(pady=5)
    player_var = tk.StringVar()
    cursor = get_connection().cursor()
    cursor.execute("SELECT name FROM players_games WHERE game_id=?", (game_id,))
    player_names = [row[0] for row in cursor.fetchall()]
    cursor.connection.close()
    ttk.Combobox(window, textvariable=player_var, values=player_names, state="readonly").pack()

    tk.Label(window, text="Generation:").pack(pady=5)
    gen_var = tk.IntVar(value=default_generation if default_generation is not None else 1)
    tk.Entry(window, textvariable=gen_var).pack()

    def submit():
        if not award_var.get() or not player_var.get() or not gen_var.get():
            messagebox.showerror("Error", "All fields required")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO funded_awards (game_id, award_name, funded_by, generation)
            VALUES (?, ?, ?, ?)
        """, (game_id, award_var.get(), player_var.get(), gen_var.get()))
        conn.commit()
        conn.close()
        refresh_callback()
        window.destroy()

    tk.Button(window, text="Submit", command=submit).pack(pady=10)


# -----------------------------
# Max Global Parameter Window
# -----------------------------
def max_global_param_window(parent, game_id, refresh_callback):
    window = tk.Toplevel(parent)
    window.title("Max Global Parameter")
    window.geometry("300x150")

    tk.Label(window, text="Select Parameter:").pack(pady=5)
    param_var = tk.StringVar()
    ttk.Combobox(window, textvariable=param_var,
                 values=["Temperature", "Oxygen", "Oceans"], state="readonly").pack()

    tk.Label(window, text="Generation:").pack(pady=5)
    gen_var = tk.IntVar()
    tk.Entry(window, textvariable=gen_var).pack()

    def submit():
        if not param_var.get() or not gen_var.get():
            messagebox.showerror("Error", "All fields required")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO max_global_parameters (game_id, parameter_name, generation)
            VALUES (?, ?, ?)
        """, (game_id, param_var.get(), gen_var.get()))
        conn.commit()
        conn.close()
        refresh_callback()
        window.destroy()

    tk.Button(window, text="Submit", command=submit).pack(pady=10)


# generation_window_fixed.py
import datetime
import tkinter as tk
from tkinter import ttk
from database import get_connection

def generation_window(parent, game_id, refresh_callback, timer_panel,
                      increment_generation_callback=None,
                      generation_label=None,
                      generation_timer_label=None,
                      current_generation_start_time=None):

    start_time = current_generation_start_time
    window = tk.Toplevel(parent)
    window.title("End Generation")
    window.geometry("520x720")

    # -----------------------------
    # Scrollable Layout
    # -----------------------------
    container = tk.Frame(window)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container)
    scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas)

    scroll_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # -----------------------------
    # Database
    # -----------------------------
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT game_number, expansions, selected_colonies_list
        FROM games
        WHERE game_id = ?
    """, (game_id,))
    game_row = cursor.fetchone()
    if not game_row:
        conn.close()
        window.destroy()
        return

    game_number, expansions_str, available_colonies_str = game_row
    expansions_list = [e.strip() for e in expansions_str.split(",")] if expansions_str else []
    available_colonies = [c.strip() for c in available_colonies_str.split(",")] if available_colonies_str else []
    venus_enabled = "Venus Next" in expansions_list
    colonies_enabled = "Colonies" in expansions_list

    # -----------------------------
    # Players
    # -----------------------------
    cursor.execute("SELECT name FROM players_games WHERE game_id = ?", (game_id,))
    players = [r[0] for r in cursor.fetchall()]

    # -----------------------------
    # Last Generation
    # -----------------------------
    cursor.execute("""
        SELECT gen_number, temp, oxygen, oceans, venus,
               temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed
        FROM generations
        WHERE game_number = ?
        ORDER BY gen_number DESC
        LIMIT 1
    """, (game_number,))
    last = cursor.fetchone()

    if last:
        (last_gen, temp, oxygen, oceans, venus,
         temp_maxed, oxygen_maxed, oceans_maxed, venus_maxed) = last
        next_gen = last_gen + 1
    else:
        next_gen = 1
        temp = oxygen = oceans = venus = 0
        temp_maxed = oxygen_maxed = oceans_maxed = venus_maxed = 0

    # -----------------------------
    # Previous TR values
    # -----------------------------
    cursor.execute("""
        SELECT name, tr
        FROM players_generations
        WHERE game_id = ?
        AND gen_num = (
            SELECT MAX(gen_num) FROM players_generations WHERE game_id = ?
        )
    """, (game_id, game_id))

    prev_tr = {name: tr for name, tr in cursor.fetchall()}

    if next_gen == 1:
        prev_tr = {player: 20 for player in players}
    conn.close()

    tk.Label(scroll_frame, text=f"Generation {next_gen}", font=("Arial", 14)).pack(pady=10)

    # -----------------------------
    # Parameter Builder
    # -----------------------------
    def build_row(label_text, value, is_maxed):
        frame = tk.Frame(scroll_frame)
        frame.pack(pady=6, fill="x", padx=20)
        tk.Label(frame, text=label_text, width=14, anchor="w").pack(side="left")

        if is_maxed:
            tk.Label(frame, text="Maxxed", fg="red").pack(side="right")
            return None, None

        max_var = tk.BooleanVar()
        chk = tk.Checkbutton(frame, text="Max", variable=max_var)
        chk.pack(side="right")

        value_var = tk.IntVar(value=value)
        entry = tk.Entry(frame, textvariable=value_var, width=6)
        entry.pack(side="right", padx=5)

        def toggle():
            entry.config(state="disabled" if max_var.get() else "normal")
        chk.config(command=toggle)

        return value_var, max_var

    temp_var, temp_max_var = build_row("Temperature", temp, temp_maxed)
    oxygen_var, oxygen_max_var = build_row("Oxygen", oxygen, oxygen_maxed)
    oceans_var, oceans_max_var = build_row("Oceans", oceans, oceans_maxed)
    if venus_enabled:
        venus_var, venus_max_var = build_row("Venus", venus, venus_maxed)
    else:
        venus_var = venus_max_var = None

    # -----------------------------
    # Terraform Ratings + Trade Fleets
    # -----------------------------
    tk.Label(scroll_frame, text="Terraform Ratings", font=("Arial", 12)).pack(pady=12)
    player_vars = {}

    # Open a new connection to fetch previous values
    conn = get_connection()
    cursor = conn.cursor()

    for player in players:
        frame = tk.Frame(scroll_frame)
        frame.pack(pady=4)
        tk.Label(frame, text=player, width=15, anchor="w").pack(side="left")

        # --- Terraform Rating ---
        default_tr = prev_tr.get(player, 20)
        tr_var = tk.IntVar(value=default_tr)
        tk.Entry(frame, textvariable=tr_var, width=6).pack(side="left", padx=5)

        # --- Trade Fleets ---
        if colonies_enabled:
            prev_fleet = 0
            cursor.execute("""
                SELECT trade_fleets
                FROM players_generations
                WHERE game_id = ? AND gen_num = (
                    SELECT MAX(gen_num) FROM players_generations WHERE game_id = ? AND name = ?
                ) AND name = ?
            """, (game_id, game_id, player, player))
            row = cursor.fetchone()
            if row:
                prev_fleet = row[0]
            fleet_var = tk.IntVar(value=prev_fleet)
            tk.Entry(frame, textvariable=fleet_var, width=5).pack(side="left", padx=5)
            tk.Label(frame, text="fleets").pack(side="left")
        else:
            fleet_var = None

        player_vars[player] = (tr_var, fleet_var)

    conn.close()  # Close connection after fetching previous fleet values

    # -----------------------------
    # Colony Data
    # -----------------------------
    colony_visit_vars = {}
    colony_count_vars = {}

    if colonies_enabled and available_colonies:
        # Pull previous colony counts for all players
        prev_colonies = {player: {} for player in players}
        conn = get_connection()
        cursor = conn.cursor()

        for player in players:
            cursor.execute("""
                SELECT colonies
                FROM players_generations
                WHERE game_id = ? AND gen_num = (
                    SELECT MAX(gen_num) FROM players_generations WHERE game_id = ? AND name = ?
                ) AND name = ?
            """, (game_id, game_id, player, player))
            row = cursor.fetchone()
            if row and row[0]:
                for part in row[0].split(","):
                    if ":" in part:
                        cname, ccount = part.split(":")
                        prev_colonies[player][cname.strip()] = int(ccount)

        conn.close()  # Close after fetching colonies

        def open_colony_selector():
            selector = tk.Toplevel(window)
            selector.title("Colonies")
            tk.Label(selector, text="Colony", width=14).grid(row=0, column=0)
            tk.Label(selector, text="Visited", width=12).grid(row=0, column=1)
            for i, player in enumerate(players):
                tk.Label(selector, text=player, width=8).grid(row=0, column=2+i)

            for r, colony in enumerate(available_colonies):
                tk.Label(selector, text=colony).grid(row=r+1, column=0)
                visit_var = tk.StringVar()
                dropdown = ttk.Combobox(selector, textvariable=visit_var,
                                        values=[""] + players, width=10, state="readonly")
                dropdown.grid(row=r+1, column=1)
                colony_visit_vars[colony] = visit_var
                colony_count_vars[colony] = {}

                for c, player in enumerate(players):
                    prev_count = prev_colonies.get(player, {}).get(colony, 0)
                    var = tk.IntVar(value=prev_count)
                    entry = tk.Entry(selector, textvariable=var, width=5)
                    entry.grid(row=r+1, column=2+c)
                    colony_count_vars[colony][player] = var

            tk.Button(selector, text="Done", command=selector.destroy).grid(
                row=len(available_colonies)+1, column=0, columnspan=4, pady=10
            )

        tk.Button(scroll_frame, text="Open Colonies Window", command=open_colony_selector).pack(pady=10)
    # -----------------------------
    # Resolve Parameter
    # -----------------------------
    def resolve_param(value_var, max_var, old_value, old_max):
        if value_var is None:
            return old_value, old_max
        if max_var.get():
            return value_var.get(), 1
        return value_var.get(), old_max

    # -----------------------------
    # Submit
    # -----------------------------
    def submit():
        end_time = datetime.datetime.now()
        duration_seconds = int((end_time - start_time).total_seconds()) if start_time else 0

        # --- Resolve new parameters ---
        new_temp, new_temp_maxed = resolve_param(temp_var, temp_max_var, temp, temp_maxed)
        new_oxygen, new_oxygen_maxed = resolve_param(oxygen_var, oxygen_max_var, oxygen, oxygen_maxed)
        new_oceans, new_oceans_maxed = resolve_param(oceans_var, oceans_max_var, oceans, oceans_maxed)
        new_venus, new_venus_maxed = resolve_param(venus_var, venus_max_var, venus, venus_maxed)

        # --- Colonies logic ---
        visited_colonies = []
        player_colony_visits = {p: [] for p in players}
        player_colony_counts = {}

        if colonies_enabled:
            for colony in available_colonies:
                visitor = colony_visit_vars.get(colony)
                if visitor:
                    player = visitor.get()
                    if player:
                        visited_colonies.append(colony)
                        player_colony_visits[player].append(colony)

            for player in players:
                parts = []
                for colony in available_colonies:
                    count = colony_count_vars[colony][player].get()
                    parts.append(f"{colony}:{count}")
                player_colony_counts[player] = ",".join(parts)

        conn = get_connection()
        cursor = conn.cursor()

        # --- Insert Generation Record ---
        cursor.execute("""
            INSERT INTO generations (
                game_number, gen_number, temp, oxygen, oceans, venus,
                temp_maxxed, oxygen_maxxed, oceans_maxxed, venus_maxxed,
                colonies_visited, start_time, end_time, duration_seconds, game_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            game_number, next_gen,
            new_temp, new_oxygen, new_oceans, new_venus,
            new_temp_maxed, new_oxygen_maxed, new_oceans_maxed, new_venus_maxed,
            ",".join(visited_colonies),
            start_time.isoformat() if start_time else None,
            end_time.isoformat(),
            duration_seconds,
            game_id
        ))

        # --- Insert / Update Player Generation ---
        # --- Insert / Update Player Generation ---
        for player in players:

            tr_var, fleet_var = player_vars[player]
            tr = tr_var.get()
            fleets = fleet_var.get() if fleet_var else 0

            colony_string = player_colony_counts.get(player, "")
            visit_string = ":".join(player_colony_visits.get(player, []))

            # Pull totals ONLY from the previous generation
            cursor.execute("""
                SELECT green_cards, blue_cards, red_cards
                FROM players_generations
                WHERE game_id = ?
                AND gen_num = ?
                AND name = ?
            """, (game_id, next_gen - 1, player))

            row = cursor.fetchone()

            if row:
                green, blue, red = row
            else:
                green = blue = red = 0

            cursor.execute("""
                INSERT INTO players_generations
                (game_id, gen_num, name, tr, trade_fleets,
                colonies, colonies_visited,
                green_cards, blue_cards, red_cards)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(game_id, gen_num, name)
                DO UPDATE SET
                    tr = excluded.tr,
                    trade_fleets = excluded.trade_fleets,
                    colonies = excluded.colonies,
                    colonies_visited = excluded.colonies_visited
            """, (
                game_id, next_gen, player,
                tr, fleets,
                colony_string, visit_string,
                green, blue, red
            ))

        conn.commit()
        conn.close()

        if increment_generation_callback:
            increment_generation_callback()
        refresh_callback()
        window.destroy()

        update_end_button(timer_panel, parent, game_id, refresh_callback,
                      increment_generation_callback=None,
                      generation_label=None,
                      generation_timer_label=None,
                      current_generation_start_time=None)

    tk.Button(scroll_frame, text="Save Generation", command=submit).pack(pady=20)