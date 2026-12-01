import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import sqlite3
import os

from player_entry_window import open_player_entry_window
from database_manager import get_all_maps, get_all_colonies
from ui_helpers import set_background
from end_button_utils import update_end_button
from game_state import set_current_game_id

DB_PATH = os.path.join(os.path.dirname(__file__), "terraforming_mars.db")


# -------------------------------------------------
# Get Next Game Number
# -------------------------------------------------
def get_next_game_number():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT MAX(game_number) FROM games")
    result = cursor.fetchone()[0]

    conn.close()

    return 1 if result is None else result + 1


# -------------------------------------------------
# Open New Game Window
# -------------------------------------------------
def open_game_window(
    parent,
    bg_label,
    game_info_label,
    game_timer,
    new_game_button,
    center_overlay,
    info_panel,
    timer_panel,
    midgame_frame,
    refresh_callback,
    generation_label=None,
    generation_timer_label=None,
    increment_generation_callback=None,
    refresh_card_panel=None,
    current_generation=1
):

    window = tk.Toplevel(parent)
    window.title("New Game Info")
    window.geometry("400x500")

    game_number = get_next_game_number()
    today_date = date.today().isoformat()
    start_time = datetime.now().isoformat()

    map_options = get_all_maps()
    colony_options = get_all_colonies()

    # -------------------------------------------------
    # Main Frame
    # -------------------------------------------------
    main_frame = tk.Frame(window)
    main_frame.pack(expand=True)

    # Game Number
    tk.Label(main_frame, text="Game Number").pack()
    tk.Entry(
        main_frame,
        textvariable=tk.StringVar(value=str(game_number)),
        state="readonly"
    ).pack()

    # Date
    tk.Label(main_frame, text="Date").pack()
    tk.Entry(
        main_frame,
        textvariable=tk.StringVar(value=today_date),
        state="readonly"
    ).pack()

    # Map
    tk.Label(main_frame, text="Map").pack()
    map_var = tk.StringVar()
    ttk.Combobox(
        main_frame,
        textvariable=map_var,
        values=map_options,
        state="readonly"
    ).pack()

    # Game Type
    tk.Label(main_frame, text="Game Type").pack()
    game_type_var = tk.StringVar()
    ttk.Combobox(
        main_frame,
        textvariable=game_type_var,
        values=["Standard", "Drafting"],
        state="readonly"
    ).pack()

    # -------------------------------------------------
    # Expansions
    # -------------------------------------------------
    tk.Label(main_frame, text="Expansions").pack(pady=(10, 0))

    expansions = {
        "Prelude": tk.BooleanVar(),
        "Prelude 2": tk.BooleanVar(),
        "Colonies": tk.BooleanVar(),
        "Venus Next": tk.BooleanVar(),
        "Turmoil": tk.BooleanVar()
    }

    expansions["Prelude"].set(True)

    expansions_frame = tk.Frame(main_frame)
    expansions_frame.pack()

    for name, var in expansions.items():
        tk.Checkbutton(expansions_frame, text=name, variable=var).pack(anchor="center")

    # -------------------------------------------------
    # Colonies Selector
    # -------------------------------------------------
    active_colonies_vars = {}
    selected_colonies = []

    colonies_button = tk.Button(main_frame, text="Select Active Colonies")
    colonies_button.pack_forget()

    def open_colony_selector():

        selector = tk.Toplevel(window)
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

        if expansions["Colonies"].get():
            colonies_button.pack(pady=5)
        else:
            colonies_button.pack_forget()
            selected_colonies.clear()
            colonies_button.config(text="Select Active Colonies")

    expansions["Colonies"].trace_add("write", update_colonies_visibility)

    # -------------------------------------------------
    # Player Count
    # -------------------------------------------------
    tk.Label(main_frame, text="Number of Players").pack()

    player_count_var = tk.IntVar(value=2)

    ttk.Combobox(
        main_frame,
        textvariable=player_count_var,
        values=[1, 2, 3, 4, 5],
        state="readonly"
    ).pack()

    # -------------------------------------------------
    # Midgame Buttons
    # -------------------------------------------------
    fund_milestone_button = None
    fund_award_button = None

    def create_midgame_buttons(game_id):

        nonlocal fund_milestone_button, fund_award_button

        from mid_game_windows import fund_milestone_window, fund_award_window

        fund_milestone_button = tk.Button(
            parent,
            text="Fund Milestone",
            width=15,
            command=lambda: fund_milestone_window(
                parent,
                game_id,
                refresh_callback,
                default_generation=current_generation
            )
        )

        fund_award_button = tk.Button(
            parent,
            text="Fund Award",
            width=15,
            command=lambda: fund_award_window(
                parent,
                game_id,
                refresh_callback,
                default_generation=current_generation
            )
        )

        fund_milestone_button.place(x=10, y=550)
        fund_award_button.place(x=150, y=550)

    # -------------------------------------------------
    # Save Game
    # -------------------------------------------------
    def save_game():

        selected_expansions = [name for name, var in expansions.items() if var.get()]

        if "Colonies" in selected_expansions and not selected_colonies:
            messagebox.showerror("Error", "Please select active colonies.")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Get map_id
        cursor.execute("SELECT map_id FROM maps WHERE name=?", (map_var.get(),))
        result = cursor.fetchone()

        if not result:
            messagebox.showerror("Error", f"Map '{map_var.get()}' not found")
            conn.close()
            return

        map_id = result[0]

        # Insert Game
        cursor.execute(
            """
            INSERT INTO games
            (game_number, date, map_id, game_type, expansions, start_time, selected_colonies_list)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                game_number,
                today_date,
                map_id,
                game_type_var.get(),
                ",".join(selected_expansions),
                start_time,
                ",".join(selected_colonies)
            )
        )

        game_id = cursor.lastrowid

        conn.commit()
        conn.close()

        # -------------------------------------------------
        # Set global game state immediately
        # -------------------------------------------------
        set_current_game_id(game_id)


        # -------------------------------------------------
        # Update Main UI
        # -------------------------------------------------
        set_background(bg_label, map_name=map_var.get())

        center_overlay.place_forget()

        info_panel.place(x=10, y=10)
        timer_panel.place(x=500, y=10)

        game_info_label.config(
            text=f"Game #{game_number}\n"
                 f"Map: {map_var.get()}\n"
                 f"Type: {game_type_var.get()}\n"
                 f"Players: {player_count_var.get()}\n"
                 f"Expansions: {', '.join(selected_expansions)}"
        )

        create_midgame_buttons(game_id)

        update_end_button(
            timer_panel,
            parent,
            game_id,
            refresh_callback,
            increment_generation_callback,
            generation_label,
            generation_timer_label
        )

        game_timer.start()

        if new_game_button:
            new_game_button.destroy()

        # -------------------------------------------------
        # Open Player Entry Window
        # -------------------------------------------------
        open_player_entry_window(
            parent,
            game_id,
            player_count_var.get(),
            selected_expansions,
            refresh_card_callback=lambda: refresh_card_panel() if refresh_card_panel else None
        )

        window.destroy()

    # -------------------------------------------------
    # Save Button
    # -------------------------------------------------
    tk.Button(
        window,
        text="Save Game",
        width=20,
        height=2,
        command=save_game
    ).pack(pady=15)