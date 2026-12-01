import tkinter as tk
from tkinter import ttk
from database_manager import get_connection, get_all_player_names, get_all_corporations, get_all_preludes, get_all_colonies

def open_player_entry_window(parent, game_id, player_count, selected_expansions, refresh_card_callback=None):
    """
    Opens the player entry window.
    
    Parameters:
    - parent: main window
    - game_id: current game ID
    - player_count: number of players
    - selected_expansions: list of selected expansions ("Prelude", "Colonies", etc.)
    - refresh_card_callback: function to call after saving to refresh the card panel
    """
    window = tk.Toplevel(parent)
    window.title("Player Entry")
    window.geometry("400x500")  # optional sizing

    # -----------------------------
    # Canvas + Scrollbar Setup
    # -----------------------------
    container = tk.Frame(window)
    container.pack(fill="both", expand=True)

    canvas = tk.Canvas(container)
    canvas.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scrollbar.pack(side="right", fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)

    # Make canvas scrollable
    scrollable_frame = tk.Frame(canvas)
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

    prelude_active = "Prelude" in selected_expansions
    colonies_active = "Colonies" in selected_expansions

    player_forms = []

    # Fetch options from database
    player_options = get_all_player_names()
    corp_options = get_all_corporations()
    prelude_options = get_all_preludes()
    colony_options = get_all_colonies() if colonies_active else []

    # -------------------------
    # Helper to destroy widgets
    # -------------------------
    def destroy_widgets(widget_list):
        for w in widget_list:
            w.destroy()
        widget_list.clear()

    # =========================
    # PLAYER LOOP
    # =========================
    for i in range(player_count):
        frame = tk.LabelFrame(scrollable_frame, text=f"Player {i+1}")
        frame.pack(fill="x", padx=10, pady=5)

        name_var = tk.StringVar()
        color_var = tk.StringVar()
        corp_var = tk.StringVar()
        cards_var = tk.IntVar()
        start_var = tk.IntVar()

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

        tk.Label(frame, text="Start Position").grid(row=2, column=0)
        tk.Entry(frame, textvariable=start_var).grid(row=2, column=1)

        tk.Label(frame, text="Corporation").grid(row=3, column=0)
        ttk.Combobox(frame, textvariable=corp_var, values=corp_options, state="readonly").grid(row=3, column=1)

        tk.Label(frame, text="Cards Kept").grid(row=4, column=0)
        tk.Entry(frame, textvariable=cards_var).grid(row=4, column=1)

        # Prelude Fields
        if prelude_active:
            tk.Label(frame, text="Prelude 1").grid(row=5, column=0)
            ttk.Combobox(frame, textvariable=prelude1_var, values=prelude_options, state="readonly").grid(row=5, column=1)

            tk.Label(frame, text="Prelude 2").grid(row=6, column=0)
            ttk.Combobox(frame, textvariable=prelude2_var, values=prelude_options, state="readonly").grid(row=6, column=1)

        form_data = {
            "name": name_var,
            "color": color_var,
            "corp": corp_var,
            "cards": cards_var,
            "prelude1": prelude1_var,
            "prelude2": prelude2_var,
            "prelude3": None,
            "colony": None,
            "prelude3_widgets": [],
            "colony_widgets": [],
            "start_position": start_var
        }

        # -------------------------
        # Dynamic Corp Handler
        # -------------------------
        def update_corp_fields(*args, frame=frame, form=form_data):
            corp = form["corp"].get()

            # VALLEY TRUST
            if prelude_active and corp == "Valley Trust":
                if form["prelude3"] is None:
                    label = tk.Label(frame, text="Prelude 3")
                    label.grid(row=7, column=0)
                    var = tk.StringVar()
                    combo = ttk.Combobox(frame, textvariable=var, values=prelude_options, state="readonly")
                    combo.grid(row=7, column=1)
                    form["prelude3"] = var
                    form["prelude3_widgets"] = [label, combo]
            else:
                destroy_widgets(form["prelude3_widgets"])
                form["prelude3"] = None

            # ARIDOR (Colonies)
            if colonies_active and corp == "Aridor":
                if form["colony"] is None:
                    label = tk.Label(frame, text="Additional Colony")
                    label.grid(row=7, column=0)
                    var = tk.StringVar()
                    combo = ttk.Combobox(frame, textvariable=var, values=colony_options, state="readonly")
                    combo.grid(row=7, column=1)
                    form["colony"] = var
                    form["colony_widgets"] = [label, combo]
            else:
                destroy_widgets(form["colony_widgets"])
                form["colony"] = None

        corp_var.trace_add("write", update_corp_fields)
        player_forms.append(form_data)

    # =========================
    # SAVE PLAYERS
    # =========================
    def save_players():
        conn = get_connection()
        cursor = conn.cursor()

        first_gen = 1  # initialize first generation

        for form in player_forms:
            prelude3_val = form["prelude3"].get() if form["prelude3"] else None
            colony_val = form["colony"].get() if form["colony"] else None

            # Insert into players_games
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
                    start_position
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                game_id,
                form["name"].get(),
                form["color"].get(),
                form["corp"].get(),
                form["cards"].get(),
                form["prelude1"].get(),
                form["prelude2"].get(),
                prelude3_val,
                colony_val,
                form["start_position"].get()
            ))

            # Initialize first generation in players_generations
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
                game_id,
                first_gen,
                form["name"].get(),
                0, 0, 0,  # green_cards, blue_cards, red_cards
                0, 0,     # tr, trade_fleets
                "", ""    # colonies, colonies_visited
            ))

        conn.commit()
        conn.close()
        window.destroy()

        # -----------------------------
        # Refresh card panel in main window
        # -----------------------------
        if refresh_card_callback:
            refresh_card_callback()
    
    # -----------------------------
    # Save Button
    # -----------------------------
    tk.Button(scrollable_frame, text="Save Players", command=save_players).pack(pady=10)