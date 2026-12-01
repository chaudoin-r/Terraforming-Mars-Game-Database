current_game_id = None
current_generation = 1

def set_current_game_id(game_id):
    global current_game_id
    current_game_id = game_id

def get_current_game_id():
    return current_game_id