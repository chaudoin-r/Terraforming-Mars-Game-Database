import sqlite3
from collections import defaultdict

DB_PATH = r'C:\Users\rmcot\Documents\Terraforming Mars\terraforming_mars.db'
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

PLAYERS = ['ryan', 'evan m', 'derrick']

def get_name_variants(player_key):
    """Return a LIKE pattern for case-insensitive matching."""
    return player_key  # used with LIKE or LOWER()

def LOWER_eq(a, b):
    return a.lower() == b.lower()

def section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

# ============================================================
# 0. Identify actual player name spellings in DB
# ============================================================
section("0. PLAYER NAME DISCOVERY")
cursor.execute("SELECT DISTINCT name FROM players_games ORDER BY name")
all_names = [r['name'] for r in cursor.fetchall()]
print("All player names in players_games:", all_names)

cursor.execute("SELECT DISTINCT player_name FROM final_scores ORDER BY player_name")
all_fs_names = [r['player_name'] for r in cursor.fetchall()]
print("All player names in final_scores:", all_fs_names)

cursor.execute("SELECT DISTINCT winner FROM games ORDER BY winner")
all_winners = [r['winner'] for r in cursor.fetchall()]
print("All winners in games:", all_winners)

cursor.execute("SELECT DISTINCT funded_by FROM funded_milestones ORDER BY funded_by")
all_ms_names = [r['funded_by'] for r in cursor.fetchall()]
print("All names in funded_milestones:", all_ms_names)

cursor.execute("SELECT DISTINCT name FROM players_generations ORDER BY name")
all_gen_names = [r['name'] for r in cursor.fetchall()]
print("All names in players_generations:", all_gen_names)

# ============================================================
# 1. WIN RATES OVERALL AND OVER TIME
# ============================================================
section("1. WIN RATES — OVERALL AND OVER TIME")

cursor.execute("""
    SELECT
        LOWER(pg.name) as player_lower,
        pg.name,
        COUNT(DISTINCT pg.game_id) as games_played,
        SUM(CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
        ROUND(100.0 * SUM(CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END) / COUNT(DISTINCT pg.game_id), 1) as win_pct
    FROM players_games pg
    JOIN games g ON pg.game_id = g.game_id
    GROUP BY LOWER(pg.name), pg.name
    ORDER BY win_pct DESC
""")
rows = cursor.fetchall()
print("\nAll players — overall win rates:")
print(f"{'Player':<20} {'Games':>6} {'Wins':>6} {'Win%':>7}")
print("-"*42)
for r in rows:
    print(f"{r['name']:<20} {r['games_played']:>6} {r['wins']:>6} {r['win_pct']:>6.1f}%")

# Win rates by time period
# Split games into halves or thirds
cursor.execute("SELECT MIN(game_number) as mn, MAX(game_number) as mx FROM games")
r = cursor.fetchone()
min_gn, max_gn = r['mn'], r['mx']
mid1 = min_gn + (max_gn - min_gn) // 3
mid2 = min_gn + 2 * (max_gn - min_gn) // 3
print(f"\nGame number range: {min_gn} to {max_gn}")
print(f"Period 1 (Early): {min_gn}–{mid1}  |  Period 2 (Mid): {mid1+1}–{mid2}  |  Period 3 (Recent): {mid2+1}–{max_gn}")

for player_kw in PLAYERS:
    print(f"\n--- {player_kw.title()} — wins by period ---")
    cursor.execute("""
        SELECT
            CASE
                WHEN g.game_number <= ? THEN 'Early'
                WHEN g.game_number <= ? THEN 'Mid'
                ELSE 'Recent'
            END as period,
            COUNT(*) as games,
            SUM(CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
            ROUND(100.0*SUM(CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*), 1) as win_pct
        FROM players_games pg
        JOIN games g ON pg.game_id = g.game_id
        WHERE LOWER(pg.name) LIKE ?
        GROUP BY period
        ORDER BY MIN(g.game_number)
    """, (mid1, mid2, f"%{player_kw}%"))
    rows = cursor.fetchall()
    for row in rows:
        print(f"  {row['period']:<8}: {row['games']} games, {row['wins']} wins ({row['win_pct']}%)")

# Game-by-game results for the 3 players
section("1b. GAME-BY-GAME RESULTS (Ryan, Evan M, Derrick)")
cursor.execute("""
    SELECT g.game_number, g.date, g.num_players, g.winner, pg.name
    FROM players_games pg
    JOIN games g ON pg.game_id = g.game_id
    WHERE LOWER(pg.name) IN ('ryan','evan m','derrick')
    ORDER BY g.game_number
""")
rows = cursor.fetchall()
print(f"\n{'#':>4}  {'Date':<12} {'Players':>7} {'Winner':<20} {'Player':<12}")
print("-"*60)
for r in rows:
    won = "*" if r['winner'] and LOWER_eq(r['winner'], r['name']) else ""
    print(f"{r['game_number']:>4}  {r['date']:<12} {r['num_players']:>7} {(r['winner'] or 'N/A'):<20} {r['name']:<12} {won}")

# ============================================================
# 2. AVERAGE FINAL SCORE
# ============================================================
section("2. AVERAGE FINAL SCORE (from final_scores)")
cursor.execute("""
    SELECT
        player_name,
        COUNT(*) as games,
        ROUND(AVG(final_points),1) as avg_score,
        MIN(final_points) as min_score,
        MAX(final_points) as max_score,
        ROUND(AVG(CASE WHEN is_winner=1 THEN final_points END),1) as avg_winning_score,
        ROUND(AVG(CASE WHEN is_winner=0 THEN final_points END),1) as avg_losing_score
    FROM final_scores
    GROUP BY player_name
    ORDER BY avg_score DESC
""")
rows = cursor.fetchall()
print(f"\n{'Player':<20} {'N':>4} {'Avg':>6} {'Min':>5} {'Max':>5} {'AvgWin':>8} {'AvgLoss':>9}")
print("-"*58)
for r in rows:
    print(f"{r['player_name']:<20} {r['games']:>4} {r['avg_score']:>6} {r['min_score']:>5} {r['max_score']:>5} {str(r['avg_winning_score']):>8} {str(r['avg_losing_score']):>9}")

# ============================================================
# 3. CORPORATION USAGE AND WIN RATES
# ============================================================
section("3. CORPORATION USAGE AND WIN RATES")
for player_kw in PLAYERS:
    print(f"\n--- {player_kw.title()} ---")
    cursor.execute("""
        SELECT
            pg.corporation,
            COUNT(*) as times_picked,
            SUM(CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
            ROUND(100.0*SUM(CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*), 0) as win_pct
        FROM players_games pg
        JOIN games g ON pg.game_id = g.game_id
        WHERE LOWER(pg.name) LIKE ?
          AND pg.corporation IS NOT NULL
        GROUP BY pg.corporation
        ORDER BY times_picked DESC, wins DESC
    """, (f"%{player_kw}%",))
    rows = cursor.fetchall()
    print(f"  {'Corporation':<30} {'Picked':>6} {'Wins':>5} {'Win%':>6}")
    print("  " + "-"*52)
    for r in rows:
        print(f"  {r['corporation']:<30} {r['times_picked']:>6} {r['wins']:>5} {r['win_pct']:>5.0f}%")

# ============================================================
# 4. PRELUDE USAGE AND WIN RATES
# ============================================================
section("4. PRELUDE USAGE AND WIN RATES")
for player_kw in PLAYERS:
    print(f"\n--- {player_kw.title()} ---")
    # Unpivot prelude1/prelude2/prelude3
    cursor.execute("""
        SELECT prelude, COUNT(*) as times,
               SUM(won) as wins,
               ROUND(100.0*SUM(won)/COUNT(*), 0) as win_pct
        FROM (
            SELECT pg.prelude1 as prelude,
                   CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END as won
            FROM players_games pg JOIN games g ON pg.game_id=g.game_id
            WHERE LOWER(pg.name) LIKE ? AND pg.prelude1 IS NOT NULL AND pg.prelude1 != ''
            UNION ALL
            SELECT pg.prelude2 as prelude,
                   CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END as won
            FROM players_games pg JOIN games g ON pg.game_id=g.game_id
            WHERE LOWER(pg.name) LIKE ? AND pg.prelude2 IS NOT NULL AND pg.prelude2 != ''
            UNION ALL
            SELECT pg.prelude3 as prelude,
                   CASE WHEN LOWER(g.winner) = LOWER(pg.name) THEN 1 ELSE 0 END as won
            FROM players_games pg JOIN games g ON pg.game_id=g.game_id
            WHERE LOWER(pg.name) LIKE ? AND pg.prelude3 IS NOT NULL AND pg.prelude3 != ''
        ) sub
        GROUP BY prelude
        ORDER BY times DESC, wins DESC
    """, (f"%{player_kw}%", f"%{player_kw}%", f"%{player_kw}%"))
    rows = cursor.fetchall()
    print(f"  {'Prelude':<35} {'Times':>5} {'Wins':>5} {'Win%':>6}")
    print("  " + "-"*54)
    for r in rows:
        print(f"  {r['prelude']:<35} {r['times']:>5} {r['wins']:>5} {r['win_pct']:>5.0f}%")

# ============================================================
# 5. CARD STRATEGY — GREEN/BLUE/RED COUNTS AT FINAL GEN
# ============================================================
section("5. CARD STRATEGY — GREEN/BLUE/RED AT FINAL GENERATION")

# Get final gen card counts per game per player
cursor.execute("""
    SELECT
        pg_gen.name,
        AVG(pg_gen.green_cards) as avg_green,
        AVG(pg_gen.blue_cards) as avg_blue,
        AVG(pg_gen.red_cards) as avg_red,
        AVG(pg_gen.green_cards + pg_gen.blue_cards + pg_gen.red_cards) as avg_total,
        COUNT(*) as games
    FROM players_generations pg_gen
    JOIN (
        SELECT g.game_id, g.final_generation
        FROM games g
    ) g_info ON pg_gen.game_id = g_info.game_id
    WHERE pg_gen.gen_num = g_info.final_generation
      AND LOWER(pg_gen.name) IN ('ryan','evan m','derrick')
    GROUP BY pg_gen.name
""")
rows = cursor.fetchall()
print(f"\n{'Player':<15} {'Games':>5} {'AvgGreen':>9} {'AvgBlue':>8} {'AvgRed':>8} {'AvgTotal':>9}")
print("-"*58)
for r in rows:
    print(f"{r['name']:<15} {r['games']:>5} {r['avg_green']:>9.1f} {r['avg_blue']:>8.1f} {r['avg_red']:>8.1f} {r['avg_total']:>9.1f}")

# Card types from players_cards (using the type column)
section("5b. CARD TYPES FROM players_cards")
cursor.execute("""
    SELECT pc.player, pc.type, COUNT(*) as card_count,
           COUNT(DISTINCT pc.game_number) as games
    FROM players_cards pc
    WHERE LOWER(pc.player) IN ('ryan','evan m','derrick')
    GROUP BY pc.player, pc.type
    ORDER BY pc.player, card_count DESC
""")
rows = cursor.fetchall()
print(f"\n{'Player':<15} {'Type':<15} {'Cards':>6} {'Games':>6} {'Avg/Game':>9}")
print("-"*55)
for r in rows:
    avg = r['card_count'] / r['games'] if r['games'] > 0 else 0
    card_type = r['type'] or 'Unknown'
    print(f"{r['player']:<15} {card_type:<15} {r['card_count']:>6} {r['games']:>6} {avg:>9.1f}")

# ============================================================
# 6. TERRAFORM RATING TRAJECTORY
# ============================================================
section("6. TERRAFORM RATING TRAJECTORY ACROSS GENERATIONS")

# Average TR per player per gen
cursor.execute("""
    SELECT gen_num, name, ROUND(AVG(tr),1) as avg_tr, COUNT(*) as samples
    FROM players_generations
    WHERE LOWER(name) IN ('ryan','evan m','derrick')
    GROUP BY gen_num, name
    ORDER BY name, gen_num
""")
rows = cursor.fetchall()

# Pivot-style display
from collections import defaultdict
tr_data = defaultdict(dict)
for r in rows:
    tr_data[r['name']][r['gen_num']] = (r['avg_tr'], r['samples'])

all_gens = sorted(set(r['gen_num'] for r in rows))
players_in_data = sorted(tr_data.keys())

print(f"\nAverage TR by generation (samples in parentheses):")
header = f"{'Gen':>4} " + " ".join(f"{p:<14}" for p in players_in_data)
print(header)
print("-" * len(header))
for gen in all_gens:
    row_str = f"{gen:>4} "
    for p in players_in_data:
        if gen in tr_data[p]:
            avg_tr, samp = tr_data[p][gen]
            row_str += f"{avg_tr:<7.1f}(n={samp:<3}) "
        else:
            row_str += f"{'N/A':<14} "
    print(row_str)

# TR gain speed: TR at gen 1 vs gen 3 vs gen 5 vs final
section("6b. TR PROGRESSION MILESTONES")
for player_kw in PLAYERS:
    print(f"\n--- {player_kw.title()} ---")
    cursor.execute("""
        SELECT gen_num, ROUND(AVG(tr),1) as avg_tr, COUNT(*) as n
        FROM players_generations
        WHERE LOWER(name) LIKE ?
        GROUP BY gen_num
        ORDER BY gen_num
    """, (f"%{player_kw}%",))
    rows = cursor.fetchall()
    for r in rows:
        print(f"  Gen {r['gen_num']:>2}: avg TR = {r['avg_tr']:>5.1f}  (n={r['n']})")

# ============================================================
# 7. TILE PLACEMENT
# ============================================================
section("7. TILE PLACEMENT ANALYSIS")

cursor.execute("""
    SELECT owner, tile_type,
           COUNT(*) as tile_count
    FROM tiles
    WHERE LOWER(owner) IN ('ryan','evan m','derrick')
    GROUP BY owner, tile_type
    ORDER BY owner, tile_count DESC
""")
rows = cursor.fetchall()
print(f"\n{'Owner':<15} {'Tile Type':<25} {'Count':>6}")
print("-"*48)
for r in rows:
    print(f"{r['owner']:<15} {r['tile_type']:<25} {r['tile_count']:>6}")

# Per-game averages
cursor.execute("""
    SELECT owner,
           COUNT(*) as total_tiles,
           SUM(CASE WHEN tile_type='greenery' THEN 1 ELSE 0 END) as greeneries,
           SUM(CASE WHEN tile_type='city' THEN 1 ELSE 0 END) as cities,
           SUM(CASE WHEN tile_type='ocean' THEN 1 ELSE 0 END) as oceans,
           COUNT(DISTINCT game_number) as games,
           ROUND(1.0*COUNT(*)/COUNT(DISTINCT game_number),2) as tiles_per_game,
           ROUND(1.0*SUM(CASE WHEN tile_type='greenery' THEN 1 ELSE 0 END)/COUNT(DISTINCT game_number),2) as greeneries_per_game,
           ROUND(1.0*SUM(CASE WHEN tile_type='city' THEN 1 ELSE 0 END)/COUNT(DISTINCT game_number),2) as cities_per_game
    FROM tiles
    WHERE LOWER(owner) IN ('ryan','evan m','derrick')
    GROUP BY owner
""")
rows = cursor.fetchall()
print(f"\n{'Owner':<15} {'Games':>5} {'Tiles/G':>8} {'Green/G':>8} {'City/G':>8}")
print("-"*48)
for r in rows:
    print(f"{r['owner']:<15} {r['games']:>5} {r['tiles_per_game']:>8.2f} {r['greeneries_per_game']:>8.2f} {r['cities_per_game']:>8.2f}")

# Also check special tiles
cursor.execute("""
    SELECT owner, special_type, COUNT(*) as count
    FROM tiles
    WHERE LOWER(owner) IN ('ryan','evan m','derrick')
      AND special_type IS NOT NULL AND special_type != ''
    GROUP BY owner, special_type
    ORDER BY owner, count DESC
""")
rows = cursor.fetchall()
if rows:
    print(f"\nSpecial tiles:")
    for r in rows:
        print(f"  {r['owner']:<15} {r['special_type']:<25} {r['count']:>4}")

# ============================================================
# 8. MILESTONE AND AWARD FUNDING
# ============================================================
section("8. MILESTONE AND AWARD FUNDING")

print("\n--- Milestones ---")
cursor.execute("""
    SELECT funded_by, milestone_name, COUNT(*) as count,
           ROUND(AVG(generation),1) as avg_gen_funded
    FROM funded_milestones
    WHERE LOWER(funded_by) IN ('ryan','evan m','derrick')
    GROUP BY funded_by, milestone_name
    ORDER BY funded_by, count DESC
""")
rows = cursor.fetchall()
print(f"{'Player':<15} {'Milestone':<30} {'Count':>5} {'Avg Gen':>8}")
print("-"*62)
for r in rows:
    ms_name = (r['milestone_name'] or 'N/A')
    fb = (r['funded_by'] or 'N/A')
    avg_gen = r['avg_gen_funded'] if r['avg_gen_funded'] is not None else 0.0
    print(f"{fb:<15} {ms_name:<30} {r['count']:>5} {avg_gen:>8.1f}")

# Per-game averages
cursor.execute("""
    SELECT funded_by,
           COUNT(*) as total_milestones,
           COUNT(DISTINCT game_id) as games,
           ROUND(1.0*COUNT(*)/COUNT(DISTINCT game_id), 2) as ms_per_game,
           ROUND(AVG(generation), 1) as avg_gen
    FROM funded_milestones
    WHERE LOWER(funded_by) IN ('ryan','evan m','derrick')
    GROUP BY funded_by
""")
rows = cursor.fetchall()
print(f"\nMilestone summary:")
for r in rows:
    print(f"  {r['funded_by']:<15}: {r['total_milestones']} total, {r['ms_per_game']:.2f}/game, avg gen funded: {r['avg_gen']:.1f}")

print("\n--- Awards ---")
cursor.execute("""
    SELECT funded_by, award_name, COUNT(*) as count,
           ROUND(AVG(generation),1) as avg_gen_funded
    FROM funded_awards
    WHERE LOWER(funded_by) IN ('ryan','evan m','derrick')
    GROUP BY funded_by, award_name
    ORDER BY funded_by, count DESC
""")
rows = cursor.fetchall()
print(f"{'Player':<15} {'Award':<30} {'Count':>5} {'Avg Gen':>8}")
print("-"*62)
for r in rows:
    aw_name = (r['award_name'] or 'N/A')
    fb2 = (r['funded_by'] or 'N/A')
    avg_gen2 = r['avg_gen_funded'] if r['avg_gen_funded'] is not None else 0.0
    print(f"{fb2:<15} {aw_name:<30} {r['count']:>5} {avg_gen2:>8.1f}")

cursor.execute("""
    SELECT funded_by,
           COUNT(*) as total_awards,
           COUNT(DISTINCT game_id) as games,
           ROUND(1.0*COUNT(*)/COUNT(DISTINCT game_id), 2) as awards_per_game,
           ROUND(AVG(generation), 1) as avg_gen
    FROM funded_awards
    WHERE LOWER(funded_by) IN ('ryan','evan m','derrick')
    GROUP BY funded_by
""")
rows = cursor.fetchall()
print(f"\nAward summary:")
for r in rows:
    print(f"  {r['funded_by']:<15}: {r['total_awards']} total, {r['awards_per_game']:.2f}/game, avg gen funded: {r['avg_gen']:.1f}")

# ============================================================
# 9. FINAL SCORE BREAKDOWN
# ============================================================
section("9. FINAL SCORE BREAKDOWN (average components)")

cursor.execute("""
    SELECT
        player_name,
        COUNT(*) as games,
        ROUND(AVG(terraform_rating),1) as avg_tr,
        ROUND(AVG(cards_points),1) as avg_cards,
        ROUND(AVG(greenery_points),1) as avg_greenery,
        ROUND(AVG(cities_points),1) as avg_cities,
        ROUND(AVG(final_points),1) as avg_total,
        ROUND(AVG(megacredits),1) as avg_mc,
        ROUND(AVG(plants),1) as avg_plants,
        ROUND(AVG(steel),1) as avg_steel,
        ROUND(AVG(titanium),1) as avg_titanium
    FROM final_scores
    WHERE LOWER(player_name) IN ('ryan','evan m','derrick')
    GROUP BY player_name
""")
rows = cursor.fetchall()
print(f"\n{'Player':<15} {'N':>3} {'TR':>5} {'Cards':>6} {'Green':>6} {'Cities':>7} {'Total':>6}")
print("-"*52)
for r in rows:
    print(f"{r['player_name']:<15} {r['games']:>3} {r['avg_tr']:>5.1f} {r['avg_cards']:>6.1f} {r['avg_greenery']:>6.1f} {r['avg_cities']:>7.1f} {r['avg_total']:>6.1f}")

print(f"\nResource breakdown (averages at game end):")
print(f"{'Player':<15} {'MC':>6} {'Plants':>7} {'Steel':>6} {'Ti':>6}")
print("-"*40)
for r in rows:
    print(f"{r['player_name']:<15} {r['avg_mc']:>6.1f} {r['avg_plants']:>7.1f} {r['avg_steel']:>6.1f} {r['avg_titanium']:>6.1f}")

# Awards points detail
cursor.execute("""
    SELECT player_name, awards, second_place_awards, COUNT(*) as games
    FROM final_scores
    WHERE LOWER(player_name) IN ('ryan','evan m','derrick')
      AND awards IS NOT NULL
    ORDER BY player_name, games DESC
""")
rows = cursor.fetchall()
print(f"\nAward point strings (raw, first 10 per player):")
awards_agg = defaultdict(list)
for r in rows:
    awards_agg[r['player_name']].append((r['awards'], r['second_place_awards']))

for player, entries in awards_agg.items():
    # parse award points
    total_award_pts = []
    for a, sa in entries:
        pts = 0
        try:
            # awards might be a number or a JSON string
            if a and str(a).lstrip('-').isdigit():
                pts += int(a)
            if sa and str(sa).lstrip('-').isdigit():
                pts += int(sa)
        except:
            pass
        total_award_pts.append(pts)
    if total_award_pts:
        avg = sum(total_award_pts)/len(total_award_pts)
        print(f"  {player}: avg award pts (parsed numerics) = {avg:.1f} over {len(total_award_pts)} games")

# Try numeric awards columns
cursor.execute("""
    SELECT player_name,
           COUNT(*) as n,
           ROUND(AVG(CAST(awards AS REAL)), 2) as avg_award_pts,
           ROUND(AVG(CAST(second_place_awards AS REAL)), 2) as avg_second_pts
    FROM final_scores
    WHERE LOWER(player_name) IN ('ryan','evan m','derrick')
    GROUP BY player_name
""")
rows = cursor.fetchall()
print(f"\nAward/second-place points (if stored numerically):")
for r in rows:
    print(f"  {r['player_name']}: avg 1st-place pts={r['avg_award_pts']}, avg 2nd-place pts={r['avg_second_pts']}")

# ============================================================
# 10. HEAD-TO-HEAD RECORDS
# ============================================================
section("10. HEAD-TO-HEAD RECORDS (Ryan vs Evan M vs Derrick)")

# Games all three played together
cursor.execute("""
    SELECT DISTINCT g.game_id, g.game_number, g.date, g.winner, g.num_players
    FROM games g
    WHERE EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='ryan')
      AND EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='evan m')
      AND EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='derrick')
    ORDER BY g.game_number
""")
all3_games = cursor.fetchall()
print(f"\nGames with ALL THREE (Ryan, Evan M, Derrick): {len(all3_games)}")
for r in all3_games:
    print(f"  Game {r['game_number']} ({r['date']}) [{r['num_players']}p] — Winner: {r['winner']}")

# Count wins
all3_game_ids = [r['game_id'] for r in all3_games]
if all3_game_ids:
    winners = defaultdict(int)
    for r in all3_games:
        if r['winner']:
            winners[r['winner'].lower()] += 1
    print(f"\n  Win counts in 3-player-overlap games:")
    for name, w in sorted(winners.items(), key=lambda x: -x[1]):
        print(f"    {name}: {w} wins out of {len(all3_games)}")

# Ryan vs Evan M (any game both play)
print(f"\n--- Ryan vs Evan M (games both played) ---")
cursor.execute("""
    SELECT g.game_id, g.game_number, g.date, g.winner
    FROM games g
    WHERE EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='ryan')
      AND EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='evan m')
    ORDER BY g.game_number
""")
rows = cursor.fetchall()
ryan_wins = sum(1 for r in rows if r['winner'] and r['winner'].lower()=='ryan')
evan_wins = sum(1 for r in rows if r['winner'] and r['winner'].lower()=='evan m')
print(f"  Games together: {len(rows)}")
print(f"  Ryan wins: {ryan_wins} ({100*ryan_wins/len(rows):.0f}%)")
print(f"  Evan M wins: {evan_wins} ({100*evan_wins/len(rows):.0f}%)")

print(f"\n--- Ryan vs Derrick (games both played) ---")
cursor.execute("""
    SELECT g.game_id, g.game_number, g.date, g.winner
    FROM games g
    WHERE EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='ryan')
      AND EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='derrick')
    ORDER BY g.game_number
""")
rows = cursor.fetchall()
ryan_wins = sum(1 for r in rows if r['winner'] and r['winner'].lower()=='ryan')
derrick_wins = sum(1 for r in rows if r['winner'] and r['winner'].lower()=='derrick')
print(f"  Games together: {len(rows)}")
print(f"  Ryan wins: {ryan_wins} ({100*ryan_wins/len(rows):.0f}%)")
print(f"  Derrick wins: {derrick_wins} ({100*derrick_wins/len(rows):.0f}%)")

print(f"\n--- Evan M vs Derrick (games both played) ---")
cursor.execute("""
    SELECT g.game_id, g.game_number, g.date, g.winner
    FROM games g
    WHERE EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='evan m')
      AND EXISTS (SELECT 1 FROM players_games pg WHERE pg.game_id=g.game_id AND LOWER(pg.name)='derrick')
    ORDER BY g.game_number
""")
rows = cursor.fetchall()
evan_wins = sum(1 for r in rows if r['winner'] and r['winner'].lower()=='evan m')
derrick_wins = sum(1 for r in rows if r['winner'] and r['winner'].lower()=='derrick')
print(f"  Games together: {len(rows)}")
print(f"  Evan M wins: {evan_wins} ({100*evan_wins/len(rows):.0f}%)")
print(f"  Derrick wins: {derrick_wins} ({100*derrick_wins/len(rows):.0f}%)")

# ============================================================
# 11. SUPPLEMENTARY: TR at start vs end, card efficiency
# ============================================================
section("11. SUPPLEMENTARY ANALYSIS")

# Starting TR (gen 1) and ending TR
print("\n--- Starting TR (gen 1) and Final TR ---")
cursor.execute("""
    SELECT pg_gen.name,
           ROUND(AVG(CASE WHEN gen_num=1 THEN tr END),1) as avg_start_tr,
           ROUND(AVG(CASE WHEN gen_num=g.final_generation THEN tr END),1) as avg_final_tr,
           ROUND(AVG(CASE WHEN gen_num=1 THEN tr END), 1) as gen1_tr,
           COUNT(DISTINCT pg_gen.game_id) as games
    FROM players_generations pg_gen
    JOIN games g ON pg_gen.game_id = g.game_id
    WHERE LOWER(pg_gen.name) IN ('ryan','evan m','derrick')
    GROUP BY pg_gen.name
""")
rows = cursor.fetchall()
for r in rows:
    print(f"  {r['name']}: start TR={r['avg_start_tr']}, final TR={r['avg_final_tr']}, games={r['games']}")

# Score vs TR correlation (are high TR players winning?)
print("\n--- TR vs Score components (wins only) ---")
cursor.execute("""
    SELECT player_name,
           ROUND(AVG(CASE WHEN is_winner=1 THEN terraform_rating END),1) as win_tr,
           ROUND(AVG(CASE WHEN is_winner=0 THEN terraform_rating END),1) as loss_tr,
           ROUND(AVG(CASE WHEN is_winner=1 THEN cards_points END),1) as win_cards,
           ROUND(AVG(CASE WHEN is_winner=0 THEN cards_points END),1) as loss_cards,
           ROUND(AVG(CASE WHEN is_winner=1 THEN greenery_points END),1) as win_green,
           ROUND(AVG(CASE WHEN is_winner=0 THEN greenery_points END),1) as loss_green,
           ROUND(AVG(CASE WHEN is_winner=1 THEN cities_points END),1) as win_cities,
           ROUND(AVG(CASE WHEN is_winner=0 THEN cities_points END),1) as loss_cities
    FROM final_scores
    WHERE LOWER(player_name) IN ('ryan','evan m','derrick')
    GROUP BY player_name
""")
rows = cursor.fetchall()
print(f"{'Player':<15} {'WinTR':>6} {'LossTR':>7} {'WinCards':>9} {'LossCards':>10} {'WinGrn':>7} {'LossGrn':>8}")
print("-"*65)
for r in rows:
    print(f"{r['player_name']:<15} {str(r['win_tr']):>6} {str(r['loss_tr']):>7} {str(r['win_cards']):>9} {str(r['loss_cards']):>10} {str(r['win_green']):>7} {str(r['loss_green']):>8}")

# Cards kept at start
print("\n--- Cards Kept at Game Start ---")
cursor.execute("""
    SELECT name, ROUND(AVG(cards_kept),1) as avg_cards_kept, COUNT(*) as games
    FROM players_games
    WHERE LOWER(name) IN ('ryan','evan m','derrick')
    GROUP BY name
""")
rows = cursor.fetchall()
for r in rows:
    print(f"  {r['name']}: avg cards kept = {r['avg_cards_kept']} (n={r['games']})")

# Win rate by cards_kept
print("\n--- Win Rate by Cards Kept ---")
cursor.execute("""
    SELECT pg.name, pg.cards_kept,
           COUNT(*) as games,
           SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
           ROUND(100.0*SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*),0) as win_pct
    FROM players_games pg JOIN games g ON pg.game_id=g.game_id
    WHERE LOWER(pg.name) IN ('ryan','evan m','derrick')
      AND pg.cards_kept IS NOT NULL
    GROUP BY pg.name, pg.cards_kept
    ORDER BY pg.name, pg.cards_kept
""")
rows = cursor.fetchall()
for r in rows:
    print(f"  {r['name']:<15} kept={r['cards_kept']:>3}: {r['games']} games, {r['wins']} wins ({r['win_pct']:.0f}%)")

# Recent trend — last 20 games win rates
section("11b. RECENT FORM — LAST 20 GAMES")
cursor.execute("SELECT MAX(game_number) as mx FROM games")
last_gn = cursor.fetchone()['mx']
cutoff = last_gn - 19
print(f"\nLast 20 games: game_number {cutoff} to {last_gn}")
cursor.execute("""
    SELECT pg.name,
           COUNT(*) as games,
           SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
           ROUND(100.0*SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*),1) as win_pct
    FROM players_games pg JOIN games g ON pg.game_id=g.game_id
    WHERE LOWER(pg.name) IN ('ryan','evan m','derrick')
      AND g.game_number >= ?
    GROUP BY pg.name
""", (cutoff,))
rows = cursor.fetchall()
for r in rows:
    print(f"  {r['name']:<15}: {r['games']} games, {r['wins']} wins ({r['win_pct']}%)")

# First 20 games
cursor.execute("SELECT MIN(game_number) as mn FROM games")
first_gn = cursor.fetchone()['mn']
print(f"\nFirst 20 games: game_number {first_gn} to {first_gn+19}")
cursor.execute("""
    SELECT pg.name,
           COUNT(*) as games,
           SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
           ROUND(100.0*SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*),1) as win_pct
    FROM players_games pg JOIN games g ON pg.game_id=g.game_id
    WHERE LOWER(pg.name) IN ('ryan','evan m','derrick')
      AND g.game_number < ? + 20
    GROUP BY pg.name
""", (first_gn,))
rows = cursor.fetchall()
for r in rows:
    print(f"  {r['name']:<15}: {r['games']} games, {r['wins']} wins ({r['win_pct']}%)")

# ============================================================
# 12. TOP CARDS BY PLAYER
# ============================================================
section("12. MOST-PLAYED CARDS BY PLAYER")
for player_kw in PLAYERS:
    print(f"\n--- {player_kw.title()} — Top 20 Cards ---")
    cursor.execute("""
        SELECT pc.card, pc.type, COUNT(*) as times_played,
               COUNT(DISTINCT pc.game_number) as games_played
        FROM players_cards pc
        WHERE LOWER(pc.player) LIKE ?
        GROUP BY pc.card, pc.type
        ORDER BY times_played DESC
        LIMIT 20
    """, (f"%{player_kw}%",))
    rows = cursor.fetchall()
    for r in rows:
        print(f"  {r['card']:<40} [{r['type']:<8}] x{r['times_played']} in {r['games_played']} games")

# ============================================================
# 13. GAME CONTEXT — MAP / EXPANSIONS / PLAYER COUNT
# ============================================================
section("13. PERFORMANCE BY GAME CONTEXT")

print("\n--- Win rate by map ---")
cursor.execute("""
    SELECT g.map_id, pg.name,
           COUNT(*) as games,
           SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
           ROUND(100.0*SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*),0) as win_pct
    FROM players_games pg JOIN games g ON pg.game_id=g.game_id
    WHERE LOWER(pg.name) IN ('ryan','evan m','derrick')
    GROUP BY g.map_id, pg.name
    ORDER BY g.map_id, pg.name
""")
rows = cursor.fetchall()
for r in rows:
    print(f"  Map {r['map_id']:<5} {r['name']:<15}: {r['games']} games, {r['wins']} wins ({r['win_pct']:.0f}%)")

print("\n--- Win rate by player count ---")
cursor.execute("""
    SELECT g.num_players, pg.name,
           COUNT(*) as games,
           SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END) as wins,
           ROUND(100.0*SUM(CASE WHEN LOWER(g.winner)=LOWER(pg.name) THEN 1 ELSE 0 END)/COUNT(*),0) as win_pct
    FROM players_games pg JOIN games g ON pg.game_id=g.game_id
    WHERE LOWER(pg.name) IN ('ryan','evan m','derrick')
    GROUP BY g.num_players, pg.name
    ORDER BY g.num_players, pg.name
""")
rows = cursor.fetchall()
for r in rows:
    print(f"  {r['num_players']}p — {r['name']:<15}: {r['games']} games, {r['wins']} wins ({r['win_pct']:.0f}%)")

# ============================================================
# 14. COLONY USAGE (if relevant)
# ============================================================
section("14. COLONY USAGE")
cursor.execute("""
    SELECT name, colony, COUNT(*) as n
    FROM players_games
    WHERE LOWER(name) IN ('ryan','evan m','derrick')
      AND colony IS NOT NULL AND colony != ''
    GROUP BY name, colony
    ORDER BY name, n DESC
""")
rows = cursor.fetchall()
if rows:
    print(f"\nColony starting assignments:")
    for r in rows:
        print(f"  {r['name']:<15} {r['colony']:<20} n={r['n']}")
else:
    print("No colony data found in players_games.colony column.")

# ============================================================
# 15. GAMES TABLE QUICK STATS
# ============================================================
section("15. GAMES OVERVIEW")
cursor.execute("""
    SELECT date, game_number, num_players, winner, final_generation, expansions
    FROM games
    ORDER BY game_number
""")
rows = cursor.fetchall()
print(f"\n{'#':>4} {'Date':<12} {'P':>2} {'Gen':>4} {'Winner':<20} {'Expansions'}")
print("-"*72)
for r in rows:
    print(f"{r['game_number']:>4} {r['date']:<12} {r['num_players']:>2} {(r['final_generation'] or 0):>4} {(r['winner'] or 'N/A'):<20} {r['expansions'] or ''}")

print("\n\n=== ANALYSIS COMPLETE ===")
conn.close()
