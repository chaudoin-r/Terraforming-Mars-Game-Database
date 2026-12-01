import tkinter as tk
from tkinter import ttk, messagebox
from database_manager import get_connection

def end_game_window(parent, game_id, refresh_callback):
    window = tk.Toplevel(parent)
    window.title("End Game")
    window.geometry("900x600")

    conn = get_connection()
    cursor = conn.cursor()

    # -----------------------------
    # Get Game Info
    # -----------------------------
    cursor.execute("""
        SELECT expansions, selected_colonies_list
        FROM games WHERE game_id = ?
    """, (game_id,))
    game_row = cursor.fetchone()
    if not game_row:
        messagebox.showerror("Error", "Game not found")
        window.destroy()
        return

    expansions_str, selected_colonies_str = game_row
    expansions_list = [e.strip() for e in expansions_str.split(",")] if expansions_str else []
    available_colonies = [c.strip() for c in selected_colonies_str.split(",")] if selected_colonies_str else []

    colonies_enabled = "Colonies" in expansions_list

    # -----------------------------
    # Get Players
    # -----------------------------
    cursor.execute("SELECT name FROM players_games WHERE game_id = ?", (game_id,))
    player_names = [row[0] for row in cursor.fetchall()]

    # -----------------------------
    # Get Awards
    # -----------------------------
    cursor.execute("""
        SELECT name FROM awards WHERE map_id = (SELECT map_id FROM games WHERE game_id = ?)
    """, (game_id,))
    award_names = [row[0] for row in cursor.fetchall()]

    cursor.execute("""
        SELECT name FROM milestones WHERE map_id = (SELECT map_id FROM games WHERE game_id = ?)
    """, (game_id,))
    milestone_names = [row[0] for row in cursor.fetchall()]

    funded_milestones = {}
    cursor.execute("SELECT milestone_name, funded_by FROM funded_milestones WHERE game_id=?", (game_id,))
    for milestone, player in cursor.fetchall():
        funded_milestones[milestone] = player

 
    # -----------------------------
    # Create Notebook (Tabs)
    # -----------------------------
    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True)

    player_vars = {player: {} for player in player_names}

    # -----------------------------
    # Production Tab
    # -----------------------------
    prod_frame = tk.Frame(notebook)
    notebook.add(prod_frame, text="Production")
    resources = ["MegaCredits", "Steel", "Titanium", "Plants", "Energy", "Heat"]

    for col, player in enumerate(player_names):
        tk.Label(prod_frame, text=player, font=("Arial", 10, "bold")).grid(row=0, column=col+1, padx=5)
        player_vars[player]["resources"] = {}
        for row, res in enumerate(resources, start=1):
            tk.Label(prod_frame, text=res).grid(row=row, column=0, sticky="w", padx=5)
            var = tk.IntVar(value=0)
            tk.Entry(prod_frame, textvariable=var, width=8).grid(row=row, column=col+1, padx=5, pady=2)
            player_vars[player]["resources"][res] = var

    # -----------------------------
    # Colonies Tab
    # -----------------------------
    if colonies_enabled and available_colonies:
        colony_frame = tk.Frame(notebook)
        notebook.add(colony_frame, text="Colonies")
        for col, player in enumerate(player_names):
            tk.Label(colony_frame, text=player, font=("Arial", 10, "bold")).grid(row=0, column=col+1, padx=5)
            player_vars[player]["colonies"] = {}
            for row, colony in enumerate(available_colonies, start=1):
                tk.Label(colony_frame, text=colony).grid(row=row, column=0, sticky="w", padx=5)
                var = tk.IntVar(value=0)
                tk.Entry(colony_frame, textvariable=var, width=5).grid(row=row, column=col+1, padx=5, pady=2)
                player_vars[player]["colonies"][colony] = var

    # -----------------------------
    # TR & Points Tab
    # -----------------------------
    points_frame = tk.Frame(notebook)
    notebook.add(points_frame, text="TR & Points")
    points_labels = ["Terraform Rating", "Cards", "Greenery", "Cities", "Final Points"]

    for col, player in enumerate(player_names):
        tk.Label(points_frame, text=player, font=("Arial", 10, "bold")).grid(row=0, column=col+1, padx=5)
        player_vars[player]["points"] = {}
        for row, label in enumerate(points_labels, start=1):
            tk.Label(points_frame, text=label).grid(row=row, column=0, sticky="w", padx=5)
            var = tk.IntVar(value=0)
            tk.Entry(points_frame, textvariable=var, width=8).grid(row=row, column=col+1, padx=5, pady=2)
            player_vars[player]["points"][label] = var


    # -----------------------------
    # Milestones Tab
    # -----------------------------
    milestones_frame = tk.Frame(notebook)
    notebook.add(milestones_frame, text="Milestones")

    # Header row: players
    for col, player in enumerate(player_names):
        tk.Label(milestones_frame, text=player, font=("Arial", 10, "bold")).grid(row=0, column=col+1, padx=5)

    # Rows: only funded milestones
    for row, (milestone, funded_player) in enumerate(funded_milestones.items(), start=1):
        tk.Label(milestones_frame, text=milestone, font=("Arial", 10)).grid(row=row, column=0, sticky="w", padx=5)
        for col, player in enumerate(player_names):
            text = "✅" if funded_player == player else ""
            tk.Label(milestones_frame, text=text).grid(row=row, column=col+1)


    # -----------------------------
    # Awards Tab
    # -----------------------------
    awards_frame = tk.Frame(notebook)
    notebook.add(awards_frame, text="Awards")

    # Get funded awards for this game
    funded_awards = {}
    cursor.execute("SELECT award_name FROM funded_awards WHERE game_id=?", (game_id,))
    for row in cursor.fetchall():
        funded_awards[row[0]] = True  # value doesn't matter, just track existence

    # Header row: players
    for col, player in enumerate(player_names):
        tk.Label(awards_frame, text=player, font=("Arial", 10, "bold")).grid(row=0, column=col*2+1, padx=5)
        tk.Label(awards_frame, text="2nd", font=("Arial", 10, "bold")).grid(row=0, column=col*2+2, padx=5)
        player_vars[player]["awards"] = {}
        player_vars[player]["second_awards"] = {}

    # Rows: only funded awards
    for row, award in enumerate(funded_awards.keys(), start=1):
        tk.Label(awards_frame, text=award, font=("Arial", 10)).grid(row=row, column=0, sticky="w", padx=5)
        for col, player in enumerate(player_names):
            # 1st place checkbox
            var1 = tk.BooleanVar(value=False)
            tk.Checkbutton(awards_frame, variable=var1).grid(row=row, column=col*2+1)
            player_vars[player]["awards"][award] = var1

            # 2nd place checkbox
            var2 = tk.BooleanVar(value=False)
            tk.Checkbutton(awards_frame, variable=var2).grid(row=row, column=col*2+2)
            player_vars[player]["second_awards"][award] = var2




    # -----------------------------
    # Winner Tab
    # -----------------------------
    winner_frame = tk.Frame(notebook)
    notebook.add(winner_frame, text="Winner")
    tk.Label(winner_frame, text="Select Winner").pack(pady=5)
    winner_var = tk.StringVar()
    ttk.Combobox(winner_frame, textvariable=winner_var, values=player_names, state="readonly").pack(pady=5)

    # -----------------------------
    # Submit Button
    # -----------------------------
    def submit_endgame():
        conn = get_connection()
        cursor = conn.cursor()
        for player, data in player_vars.items():
            cursor.execute("""
                INSERT INTO final_scores (
                    game_id, player_name, megacredits, steel, titanium, plants, energy, heat,
                    colonies, terraform_rating, awards, second_place_awards,
                    cards_points, greenery_points, cities_points, final_points
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                game_id,
                player,
                data["resources"]["MegaCredits"].get(),
                data["resources"]["Steel"].get(),
                data["resources"]["Titanium"].get(),
                data["resources"]["Plants"].get(),
                data["resources"]["Energy"].get(),
                data["resources"]["Heat"].get(),
                ",".join(f"{col}:{var.get()}" for col, var in data.get("colonies", {}).items()),
                data["points"]["Terraform Rating"].get(),
                ",".join(k for k, v in data.get("awards", {}).items() if v.get()),
                ",".join(k for k, v in data.get("second_awards", {}).items() if v.get()),
                data["points"]["Cards"].get(),
                data["points"]["Greenery"].get(),
                data["points"]["Cities"].get(),
                data["points"]["Final Points"].get()
            ))
        cursor.execute("UPDATE games SET winner=? WHERE game_id=?", (winner_var.get(), game_id))
        conn.commit()
        conn.close()
        refresh_callback()
        window.destroy()

    tk.Button(window, text="Submit End Game", command=submit_endgame).pack(pady=10)
