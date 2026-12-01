import database_manager as db

# Add players
ryan = db.add_player("Ryan")
alex = db.add_player("Alex")

# Create game
game_id = db.create_game({
    "game_number": 1,
    "date": "2026-02-15",
    "map": "Tharsis",
    "game_type": "Drafting",
    "expansions": "Prelude",
    "num_players": 2,
    "duration_minutes": 150
})

# Add players to game
ryan_gp = db.add_player_to_game(game_id, ryan, "Red", 1)
alex_gp = db.add_player_to_game(game_id, alex, "Blue", 2)

# Add start data
db.add_start_data(ryan_gp, {
    "corporation": "Tharsis Republic",
    "prelude1": "Allied Banks",
    "prelude2": "Business Empire",
    "cards_kept": 5
})

print("Test data inserted!")
