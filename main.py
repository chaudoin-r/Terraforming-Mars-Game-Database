import tkinter as tk
from PIL import Image, ImageTk
import os
from datetime import datetime

from add_game_window import open_game_window
from database import get_connection
from game_state import get_current_game_id

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = os.path.dirname(__file__)
ASSETS_PATH = os.path.join(BASE_DIR, "assets")

# -----------------------------
# Generation State
# -----------------------------
current_generation = 1
current_generation_start_time = None

def get_db_generation(game_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT MAX(gen_number)
        FROM generations
        WHERE game_id=?
    """, (game_id,))

    result = cursor.fetchone()[0]
    conn.close()

    return result if result else 1


def set_generation(gen):
    global current_generation, current_generation_start_time
    current_generation = gen
    current_generation_start_time = datetime.now()


def increment_generation():
    global current_generation, current_generation_start_time
    current_generation += 1
    current_generation_start_time = datetime.now()


# -----------------------------
# Game Timer
# -----------------------------
class GameTimer:

    def __init__(self, label):
        self.label = label
        self.start_time = None
        self.running = False

    def start(self):
        self.start_time = datetime.now()
        self.running = True
        self.update()

    def stop(self):
        self.running = False

    def update(self):
        if not self.running:
            return

        elapsed = datetime.now() - self.start_time
        seconds = int(elapsed.total_seconds())

        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        self.label.config(
            text=f"Game Time: {hours:02}:{minutes:02}:{seconds:02}"
        )

        self.label.after(1000, self.update)


# -----------------------------
# Background Helper
# -----------------------------
def set_background(label, image_path):

    image = Image.open(image_path)
    image = image.resize((800, 600))

    photo = ImageTk.PhotoImage(image)

    label.config(image=photo)
    label.image = photo


# -----------------------------
# Main App
# -----------------------------
def main():

    global current_generation
    global current_generation_start_time

    root = tk.Tk()
    root.title("Terraforming Mars")
    root.geometry("800x600")

    # -----------------------------
    # Background
    # -----------------------------
    bg_label = tk.Label(root)
    bg_label.place(relwidth=1, relheight=1)

    default_bg = os.path.join(ASSETS_PATH, "default.jpg")
    set_background(bg_label, default_bg)

    # -----------------------------
    # Main Menu Overlay
    # -----------------------------
    center_overlay = tk.Frame(root, bg="black")
    center_overlay.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(
        center_overlay,
        text="Terraforming Mars",
        fg="white",
        bg="black",
        font=("Arial", 18)
    ).pack(pady=10)

    # -----------------------------
    # Info Panel
    # -----------------------------
    info_panel = tk.Frame(root, bg="black")
    info_panel.place_forget()

    game_info_label = tk.Label(
        info_panel,
        text="No Game Active",
        fg="white",
        bg="black",
        justify="left"
    )

    game_info_label.pack(padx=10, pady=10)

    # -----------------------------
    # Timer Panel
    # -----------------------------
    timer_panel = tk.Frame(root, bg="black")
    timer_panel.place_forget()

    game_timer_label = tk.Label(
        timer_panel,
        text="Game Time: 00:00:00",
        fg="white",
        bg="black",
        font=("Arial", 12)
    )

    game_timer_label.pack(pady=3)

    generation_label = tk.Label(
        timer_panel,
        text="Generation: 1",
        fg="white",
        bg="black",
        font=("Arial", 12)
    )

    generation_label.pack(pady=3)

    generation_timer_label = tk.Label(
        timer_panel,
        text="Gen Time: 00:00",
        fg="white",
        bg="black",
        font=("Arial", 12)
    )

    generation_timer_label.pack(pady=3)

    game_timer = GameTimer(game_timer_label)

    # -----------------------------
    # Card Tracker Panel
    # -----------------------------
    card_panel = tk.Frame(root, bg="black")
    card_panel.place_forget()

    tk.Label(
        card_panel,
        text="Cards Played",
        fg="white",
        bg="black",
        font=("Arial", 14)
    ).grid(row=0, column=0, columnspan=4, pady=(0, 10))

    tk.Label(card_panel, text="", bg="black", width=12).grid(row=1, column=0)

    tk.Label(card_panel, text="Automated", fg="green", bg="black",
             font=("Arial", 11, "bold")).grid(row=1, column=1)

    tk.Label(card_panel, text="Action/Effect", fg="blue", bg="black",
             font=("Arial", 11, "bold")).grid(row=1, column=2)

    tk.Label(card_panel, text="Event", fg="red", bg="black",
             font=("Arial", 11, "bold")).grid(row=1, column=3)

    def get_latest_gen_num(game_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MAX(gen_num) FROM players_generations WHERE game_id=?
        """, (game_id,))
        result = cursor.fetchone()[0]
        conn.close()
        return result if result else 1


    def update_card_count(player_name, column, delta):
        game_id = get_current_game_id()
        if not game_id:
            return

        latest_gen = get_latest_gen_num(game_id)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(f"""
            UPDATE players_generations
            SET {column} = MAX(0, {column} + ?)
            WHERE game_id=? AND gen_num=? AND name=?
        """, (delta, game_id, latest_gen, player_name))

        conn.commit()
        conn.close()

        refresh_card_panel()


    def refresh_card_panel():
        game_id = get_current_game_id()
        if not game_id:
            return

        latest_gen = get_latest_gen_num(game_id)

        # Clear previous rows
        for widget in card_panel.grid_slaves():
            if int(widget.grid_info()["row"]) > 1:
                widget.destroy()

        conn = get_connection()
        cursor = conn.cursor()

        # Ensure all players have a row for the latest generation
        cursor.execute("""
            INSERT INTO players_generations (
                game_id, gen_num, name, tr, trade_fleets, colonies,
                colonies_visited, green_cards, blue_cards, red_cards
            )
            SELECT
                g.game_id,
                ? AS gen_num,
                g.name,
                COALESCE(p.tr, 20),
                COALESCE(p.trade_fleets, 0),
                COALESCE(p.colonies, ''),
                '',
                COALESCE(p.green_cards, 0),
                COALESCE(p.blue_cards, 0),
                COALESCE(p.red_cards, 0)
            FROM players_games g
            LEFT JOIN players_generations p
                ON p.game_id = g.game_id
                AND p.name = g.name
                AND p.gen_num = (
                    SELECT MAX(gen_num) FROM players_generations
                    WHERE game_id = g.game_id
                    AND name = g.name
                )
            WHERE g.game_id = ?
            ON CONFLICT(game_id, gen_num, name) DO NOTHING
        """, (latest_gen, game_id))

        conn.commit()

        # Fetch data for display
        cursor.execute("""
            SELECT pg.name, pg.green_cards, pg.blue_cards, pg.red_cards
            FROM players_generations pg
            JOIN players_games g ON pg.game_id = g.game_id AND pg.name = g.name
            WHERE pg.game_id=? AND pg.gen_num=?
            ORDER BY g.start_position
        """, (game_id, latest_gen))

        rows = cursor.fetchall()
        conn.close()

        card_panel.place(x=10, y=120)

        # Draw the table
        for r, (name, green, blue, red) in enumerate(rows, start=2):
            tk.Label(card_panel, text=name, fg="white", bg="black", width=12)\
                .grid(row=r, column=0, padx=4, pady=4)

            for c, (value, column) in enumerate(
                [(green, "green_cards"), (blue, "blue_cards"), (red, "red_cards")],
                start=1
            ):
                frame = tk.Frame(card_panel, bg="black")
                frame.grid(row=r, column=c)

                tk.Button(frame, text="-", width=2,
                        command=lambda n=name, col=column: update_card_count(n, col, -1))\
                    .pack(side="left")

                tk.Label(frame, text=str(value), fg="white", bg="black", width=3)\
                    .pack(side="left", padx=2)

                tk.Button(frame, text="+", width=2,
                        command=lambda n=name, col=column: update_card_count(n, col, 1))\
                    .pack(side="left")

    # -----------------------------
    # Launch Game
    # -----------------------------
    def launch_game_window():

        open_game_window(
            parent=root,
            bg_label=bg_label,
            game_info_label=game_info_label,
            game_timer=game_timer,
            new_game_button=new_game_button,
            center_overlay=center_overlay,
            info_panel=info_panel,
            timer_panel=timer_panel,
            midgame_frame=None,
            refresh_callback=lambda: None,
            generation_label=generation_label,
            generation_timer_label=generation_timer_label,
            increment_generation_callback=increment_generation,
            refresh_card_panel=refresh_card_panel,
            current_generation=current_generation
        )

        set_generation(1)

    new_game_button = tk.Button(
        center_overlay,
        text="New Game",
        width=20,
        height=2,
        command=launch_game_window
    )

    new_game_button.pack(pady=15)

    root.mainloop()


if __name__ == "__main__":
    main()