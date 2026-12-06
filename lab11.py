# lab11.py
from pyspark.sql import SparkSession

PG_URL = "jdbc:postgresql://db:5432/football_db"
PG_PROPS = {
    "user": "postgres",
    "password": "postgres",
    "driver": "org.postgresql.Driver",
}

# 1. Создаём SparkSession
spark = SparkSession.builder \
    .appName("Lab11_FootballAnalysis") \
    .config("spark.jars.packages", "org.postgresql:postgresql:42.7.3") \
    .getOrCreate()
spark.sparkContext.setLogLevel("WARN")

# 2. Загружаем CSV и пишем в PostgreSQL
print(">>> Загрузка CSV в PostgreSQL...")
players_csv = spark.read.csv("data/variant_11_players.csv", header=True, inferSchema=True)
clubs_csv = spark.read.csv("data/variant_11_clubs.csv", header=True, inferSchema=True)

players_csv.write.mode("overwrite").jdbc(PG_URL, "football_players", properties=PG_PROPS)
clubs_csv.write.mode("overwrite").jdbc(PG_URL, "football_clubs", properties=PG_PROPS)

# 3. Читаем обратно и регистрируем временные представления
players_df = spark.read.jdbc(PG_URL, "football_players", properties=PG_PROPS)
clubs_df = spark.read.jdbc(PG_URL, "football_clubs", properties=PG_PROPS)
players_df.createOrReplaceTempView("players")
clubs_df.createOrReplaceTempView("clubs")

# 4. Утилита для выполнения задания
def run_and_save(query, table_name, title):
    print(f"\n{'='*70}\n{title}\n{'='*70}")
    df = spark.sql(query)
    df.show(truncate=False)
    df.write.mode("overwrite").jdbc(PG_URL, table_name, properties=PG_PROPS)
    print(f"-> Сохранено в таблицу: {table_name}")

# ===== Задание 1 =====
run_and_save("""
SELECT position, player_id, name, goals, club_name
FROM (
    SELECT p.player_id, p.name, p.position, p.goals, c.club_name,
           RANK() OVER (PARTITION BY p.position ORDER BY p.goals DESC) AS rnk
    FROM players p JOIN clubs c ON p.club_id = c.club_id
) t
WHERE rnk = 1
ORDER BY position
""", "task1_top_scorers_by_position", "Задание 1: Лучшие бомбардиры по позициям")

# ===== Задание 2 =====
run_and_save("""
SELECT c.club_name, COUNT(p.player_id) AS player_count
FROM clubs c LEFT JOIN players p ON c.club_id = p.club_id
GROUP BY c.club_name
ORDER BY player_count DESC
""", "task2_players_per_club", "Задание 2: Число игроков по клубам")

# ===== Задание 3 =====
run_and_save("""
SELECT c.club_name
FROM clubs c LEFT JOIN players p ON c.club_id = p.club_id
WHERE p.player_id IS NULL
""", "task3_clubs_without_players", "Задание 3: Клубы без игроков")

# ===== Задание 4 =====
run_and_save("""
SELECT position, AVG(age) AS avg_age
FROM players
GROUP BY position
ORDER BY position
""", "task4_avg_age_by_position", "Задание 4: Средний возраст по позиции")

# ===== Задание 5 =====
run_and_save("""
SELECT player_id, name, goals, assists, (goals + assists) AS total
FROM players
ORDER BY total DESC
LIMIT 5
""", "task5_top5_goals_assists", "Задание 5: Топ-5 по goals + assists")

# ===== Задание 6 =====
run_and_save("""
SELECT c.club_name, COUNT(p.player_id) AS player_count
FROM clubs c JOIN players p ON c.club_id = p.club_id
GROUP BY c.club_name
HAVING COUNT(p.player_id) > 20
ORDER BY player_count DESC
""", "task6_clubs_more_than_20_players", "Задание 6: Клубы с > 20 игроками")

# ===== Задание 7 =====
run_and_save("""
SELECT p.player_id, p.name, p.position, p.goals
FROM players p
JOIN (SELECT position, AVG(goals) AS avg_goals FROM players GROUP BY position) a
  ON p.position = a.position
WHERE p.goals > a.avg_goals
ORDER BY p.position, p.goals DESC
""", "task7_players_above_position_avg", "Задание 7: Игроки выше среднего по позиции")

# ===== Задание 8 =====
run_and_save("""
SELECT c.club_name, SUM(p.goals) AS total_goals
FROM clubs c JOIN players p ON c.club_id = p.club_id
GROUP BY c.club_name
HAVING SUM(p.goals) > 100
ORDER BY total_goals DESC
""", "task8_clubs_total_goals_gt_100", "Задание 8: Клубы с суммой голов > 100")

# ===== Задание 9 =====
run_and_save("""
SELECT position,
       SUM(goals) AS position_goals,
       SUM(SUM(goals)) OVER () AS total_goals,
       ROUND(SUM(goals) * 100.0 / SUM(SUM(goals)) OVER (), 2) AS share_percent
FROM players
GROUP BY position
ORDER BY share_percent DESC
""", "task9_position_goal_share", "Задание 9: Доля позиции в общем числе голов")

# ===== Задание 10 =====
run_and_save("""
SELECT c.club_name,
       COUNT(p.player_id) AS player_count,
       COALESCE(SUM(p.goals), 0) AS total_goals,
       COALESCE(SUM(p.assists), 0) AS total_assists
FROM clubs c LEFT JOIN players p ON c.club_id = p.club_id
GROUP BY c.club_name
ORDER BY c.club_name
""", "task10_club_summary", "Задание 10: Сводка по клубам")

print("\n✅ Все задания выполнены и сохранены в PostgreSQL.")
spark.stop()
