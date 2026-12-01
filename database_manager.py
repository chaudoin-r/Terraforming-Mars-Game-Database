import sqlite3
import os

# --------------------------------------------------
# Database Path (Same Logic As init_database.py)
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "terraforming_mars.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


# --------------------------------------------------
# PLAYER FUNCTIONS
# --------------------------------------------------

def add_player(name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO players (name)
        VALUES (?)
    """, (name,))

    conn.commit()

    cursor.execute("""
        SELECT player_id FROM players WHERE name = ?
    """, (name,))
    
    player_id = cursor.fetchone()[0]

    conn.close()
    return player_id


# --------------------------------------------------
# GAME CREATION
# --------------------------------------------------

def create_game(game_data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO games (
            game_number, date, map, game_type, expansions,
            num_players, duration_minutes, final_generation, winner_player_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        game_data["game_number"],
        game_data["date"],
        game_data["map"],
        game_data["game_type"],
        game_data["expansions"],
        game_data["num_players"],
        game_data["duration_minutes"],
        game_data.get("final_generation"),
        game_data.get("winner_player_id")
    ))

    game_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return game_id


# --------------------------------------------------
# PLAYER PARTICIPATION
# --------------------------------------------------

def add_player_to_game(game_id, player_id, color, start_position):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO game_players (
            game_id, player_id, color, start_position
        )
        VALUES (?, ?, ?, ?)
    """, (game_id, player_id, color, start_position))

    game_player_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return game_player_id


# --------------------------------------------------
# GAME START DATA
# --------------------------------------------------

def add_start_data(game_player_id, start_data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO game_start_data (
            game_player_id, corporation,
            prelude1, prelude2, prelude3, cards_kept
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        game_player_id,
        start_data["corporation"],
        start_data["prelude1"],
        start_data["prelude2"],
        start_data.get("prelude3"),
        start_data["cards_kept"]
    ))

    conn.commit()
    conn.close()


# --------------------------------------------------
# GLOBAL PARAMETERS
# --------------------------------------------------

def add_global_parameters(game_id, oxygen_gen, temp_gen, ocean_gen):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO global_parameters (
            game_id, oxygen_max_gen, temperature_max_gen, oceans_max_gen
        )
        VALUES (?, ?, ?, ?)
    """, (game_id, oxygen_gen, temp_gen, ocean_gen))

    conn.commit()
    conn.close()


# --------------------------------------------------
# MILESTONES
# --------------------------------------------------

def add_milestone(game_id, name, funded_by_player_id, generation):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO milestones (
            game_id, name, funded_by_player_id, generation_funded
        )
        VALUES (?, ?, ?, ?)
    """, (game_id, name, funded_by_player_id, generation))

    conn.commit()
    conn.close()


# --------------------------------------------------
# AWARDS
# --------------------------------------------------

def add_award(game_id, name, funded_by_player_id, generation):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO awards (
            game_id, name, funded_by_player_id, generation_funded
        )
        VALUES (?, ?, ?, ?)
    """, (game_id, name, funded_by_player_id, generation))

    conn.commit()
    conn.close()


# --------------------------------------------------
# PLAYER ENDGAME RESULTS
# --------------------------------------------------

def add_player_endgame(game_player_id, endgame_data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO player_endgame (
            game_player_id, final_production, trade_fleets,
            terraform_rating, awards_won, points_cards,
            points_greenery, points_cities, final_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        game_player_id,
        endgame_data["final_production"],
        endgame_data["trade_fleets"],
        endgame_data["terraform_rating"],
        endgame_data["awards_won"],
        endgame_data["points_cards"],
        endgame_data["points_greenery"],
        endgame_data["points_cities"],
        endgame_data["final_score"]
    ))

    conn.commit()
    conn.close()

def get_all_player_names():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM players ORDER BY name")
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return names

def get_all_corporations():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM corporations ORDER BY name")
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return names

def get_all_preludes():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM preludes ORDER BY name")
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return names

def get_all_colonies():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM colonies ORDER BY name")
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return names

def get_all_maps():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM maps ORDER BY map_id")
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return names
