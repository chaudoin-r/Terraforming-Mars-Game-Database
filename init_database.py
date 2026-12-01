import sqlite3
import os

# --------------------------------------------------
# Always store database in the same folder as script
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "terraforming_mars.db")


def create_database():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # --------------------------------------------------
    # PLAYERS
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS players (
        player_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    """)

    # --------------------------------------------------
    # GAMES
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS games (
        game_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_number INTEGER,
        date TEXT,
        map TEXT,
        game_type TEXT,
        expansions TEXT,
        num_players INTEGER,
        start_time TEXT,
        duration_minutes INTEGER
        duration_minutes INTEGER,
        final_generation INTEGER,
        winner_player_id INTEGER,
        FOREIGN KEY(winner_player_id) REFERENCES players(player_id)
    )
    """)

    # --------------------------------------------------
    # GAME PLAYERS (Player participation in a game)
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS game_players (
        game_player_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_id INTEGER,
        player_id INTEGER,
        color TEXT,
        start_position INTEGER,
        FOREIGN KEY(game_id) REFERENCES games(game_id),
        FOREIGN KEY(player_id) REFERENCES players(player_id)
    )
    """)

    # --------------------------------------------------
    # GAME START DATA
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS game_start_data (
        start_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_player_id INTEGER,
        corporation TEXT,
        prelude1 TEXT,
        prelude2 TEXT,
        prelude3 TEXT,
        cards_kept INTEGER,
        FOREIGN KEY(game_player_id) REFERENCES game_players(game_player_id)
    )
    """)

    # --------------------------------------------------
    # GLOBAL PARAMETERS
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS global_parameters (
        game_id INTEGER PRIMARY KEY,
        oxygen_max_gen INTEGER,
        temperature_max_gen INTEGER,
        oceans_max_gen INTEGER,
        FOREIGN KEY(game_id) REFERENCES games(game_id)
    )
    """)

    # --------------------------------------------------
    # MILESTONES
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS milestones (
        milestone_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_id INTEGER,
        name TEXT,
        funded_by_player_id INTEGER,
        generation_funded INTEGER,
        FOREIGN KEY(game_id) REFERENCES games(game_id),
        FOREIGN KEY(funded_by_player_id) REFERENCES players(player_id)
    )
    """)

    # --------------------------------------------------
    # AWARDS
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS awards (
        award_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_id INTEGER,
        name TEXT,
        funded_by_player_id INTEGER,
        generation_funded INTEGER,
        FOREIGN KEY(game_id) REFERENCES games(game_id),
        FOREIGN KEY(funded_by_player_id) REFERENCES players(player_id)
    )
    """)

    # --------------------------------------------------
    # PLAYER ENDGAME RESULTS
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_endgame (
        endgame_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_player_id INTEGER,
        final_production TEXT,
        trade_fleets INTEGER,
        terraform_rating INTEGER,
        awards_won INTEGER,
        points_cards INTEGER,
        points_greenery INTEGER,
        points_cities INTEGER,
        final_score INTEGER,
        FOREIGN KEY(game_player_id) REFERENCES game_players(game_player_id)
    )
    """)

    # --------------------------------------------------
    # COLONIES AVAILABLE IN GAME
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS colonies (
        colony_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_id INTEGER,
        colony_name TEXT,
        FOREIGN KEY(game_id) REFERENCES games(game_id)
    )
    """)

    # --------------------------------------------------
    # PLAYER COLONIES
    # --------------------------------------------------
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS player_colonies (
        player_colony_id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_player_id INTEGER,
        colony_name TEXT,
        FOREIGN KEY(game_player_id) REFERENCES game_players(game_player_id)
    )
    """)

    conn.commit()
    conn.close()

    print("Database created successfully!")
    print("Database location:", DB_PATH)


# --------------------------------------------------
# Run when script is executed directly
# --------------------------------------------------

if __name__ == "__main__":
    create_database()
