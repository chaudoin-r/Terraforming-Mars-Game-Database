import tkinter as tk
from endgame import end_game_window

def update_end_button(timer_panel, parent, game_id, refresh_callback,
                      increment_generation_callback=None,
                      generation_label=None,
                      generation_timer_label=None,
                      current_generation_start_time=None):
    """
    Replaces End Generation with End Game button if all global parameters are maxed.
    """
    from database import get_connection
    from mid_game_windows import generation_window  # import here to avoid circular import

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT temp_maxxed, oxygen_maxxed, oceans_maxxed
        FROM generations
        WHERE game_id=? 
        ORDER BY gen_number DESC
        LIMIT 1
    """, (game_id,))
    row = cursor.fetchone()
    conn.close()

    generation_maxed = row and all(row)

    # Remove existing button if present
    if hasattr(timer_panel, "end_button"):
        timer_panel.end_button.destroy()

    if generation_maxed:
        # Show End Game button
        timer_panel.end_button = tk.Button(
            timer_panel,
            text="End Game",
            width=15,
            command=lambda: end_game_window(parent, game_id, refresh_callback)
        )
        
    else:
        # Show End Generation button
        timer_panel.end_button = tk.Button(
            timer_panel,
            text="End Generation",
            width=15,
            command=lambda: generation_window(
                parent,
                game_id,
                refresh_callback, timer_panel,
                increment_generation_callback,
                generation_label,
                generation_timer_label,
                current_generation_start_time=current_generation_start_time
            )
        )

    timer_panel.end_button.pack(pady=5)
