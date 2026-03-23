import configparser


# CONFIG
config = configparser.ConfigParser()
config.read('dwh.cfg')

# DROP TABLES

staging_events_table_drop = "DROP TABLE IF EXISTS staging_events"
staging_songs_table_drop = "DROP TABLE IF EXISTS staging_songs"
songplay_table_drop = "DROP TABLE IF EXISTS songplays"
user_table_drop = "DROP TABLE IF EXISTS users"
song_table_drop = "DROP TABLE IF EXISTS songs"
artist_table_drop = "DROP TABLE IF EXISTS artists"
time_table_drop = "DROP TABLE IF EXISTS time"

# CREATE TABLES

staging_events_table_create = ("""
    CREATE TABLE IF NOT EXISTS staging_events (
        artist VARCHAR(256),
        auth VARCHAR(50),
        firstName VARCHAR(256),
        gender CHAR(1),
        itemInSession INTEGER,
        lastName VARCHAR(256),
        length DECIMAL(10,5),
        level VARCHAR(10),
        location VARCHAR(256),
        method VARCHAR(10),
        page VARCHAR(50),
        registration BIGINT,
        sessionId INTEGER,
        song VARCHAR(256),
        status INTEGER,
        ts BIGINT,
        userAgent VARCHAR(500),
        userId INTEGER
    )
""")

staging_songs_table_create = ("""
    CREATE TABLE IF NOT EXISTS staging_songs (
        num_songs INTEGER,
        artist_id VARCHAR(18),
        artist_latitude DECIMAL(9,6),
        artist_longitude DECIMAL(9,6),
        artist_location VARCHAR(256),
        artist_name VARCHAR(256),
        song_id VARCHAR(18),
        title VARCHAR(256),
        duration DECIMAL(10,5),
        year INTEGER
    )
""")

songplay_table_create = ("""
    CREATE TABLE IF NOT EXISTS songplays (
        songplay_id INTEGER IDENTITY(0,1) PRIMARY KEY,
        start_time TIMESTAMP NOT NULL,
        user_id INTEGER NOT NULL,
        level VARCHAR(10),
        song_id VARCHAR(18),
        artist_id VARCHAR(18),
        session_id INTEGER,
        location VARCHAR(256),
        user_agent VARCHAR(500)
    )
    DISTKEY(user_id)
    SORTKEY(start_time);
""")

user_table_create = ("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        first_name VARCHAR(256),
        last_name VARCHAR(256),
        gender CHAR(1),
        level VARCHAR(10)
    )
    DISTSTYLE ALL;
""")

song_table_create = ("""
    CREATE TABLE IF NOT EXISTS songs (
        song_id VARCHAR(18) PRIMARY KEY,
        title VARCHAR(256),
        artist_id VARCHAR(18),
        year INTEGER,
        duration DECIMAL(10,5)
    )
    DISTKEY(song_id);
""")

artist_table_create = ("""
    CREATE TABLE IF NOT EXISTS artists (
        artist_id VARCHAR(18) PRIMARY KEY,
        name VARCHAR(256),
        location VARCHAR(256),
        latitude DECIMAL(9,6),
        longitude DECIMAL(9,6)
    )
    DISTSTYLE ALL;
""")

time_table_create = ("""
    CREATE TABLE IF NOT EXISTS time (
        start_time TIMESTAMP PRIMARY KEY,
        hour INTEGER,
        day INTEGER,
        week INTEGER,
        month INTEGER,
        year INTEGER,
        weekday INTEGER
    )
    DISTKEY(start_time)
    SORTKEY(start_time);
""")

# STAGING TABLES

staging_events_copy = ("""
    copy staging_events from {data_bucket}
    credentials 'aws_iam_role={role_arn}'
    region 'us-west-2' format as JSON {log_json_path}
    timeformat as 'epochmillisecs';
""").format(data_bucket=config['S3']['LOG_DATA'], role_arn=config['IAM_ROLE']['ARN'], log_json_path=config['S3']['LOG_JSONPATH'])

staging_songs_copy = ("""
    copy staging_songs from {data_bucket}
    credentials 'aws_iam_role={role_arn}'
    region 'us-west-2' format as JSON 'auto';
""").format(data_bucket=config['S3']['SONG_DATA'], role_arn=config['IAM_ROLE']['ARN'])

# FINAL TABLES

songplay_table_insert = ("""
    INSERT INTO songplays (start_time, user_id, level, song_id, artist_id, session_id, location, user_agent)
    SELECT 
        TIMESTAMP 'epoch' + se.ts/1000 * INTERVAL '1 second' AS start_time,
        se.userId,
        se.level,
        ss.song_id,
        ss.artist_id,
        se.sessionId,
        se.location,
        se.userAgent
    FROM staging_events se
    LEFT JOIN staging_songs ss 
        ON se.song = ss.title 
        AND se.artist = ss.artist_name 
        AND se.length = ss.duration
    WHERE se.page = 'NextSong'
    AND se.userId IS NOT NULL;
""")

user_table_insert = ("""
    INSERT INTO users (user_id, first_name, last_name, gender, level)
    SELECT DISTINCT
        userId,
        firstName,
        lastName,
        gender,
        level
    FROM (
        SELECT 
            userId,
            firstName,
            lastName,
            gender,
            level,
            ROW_NUMBER() OVER (PARTITION BY userId ORDER BY ts DESC) AS rn
        FROM staging_events
        WHERE userId IS NOT NULL
        AND page = 'NextSong'
    )
    WHERE rn = 1;
""")

song_table_insert = ("""
    INSERT INTO songs (song_id, title, artist_id, year, duration)
    SELECT DISTINCT
        song_id,
        title,
        artist_id,
        year,
        duration
    FROM staging_songs
    WHERE song_id IS NOT NULL;
""")

artist_table_insert = ("""
    INSERT INTO artists (artist_id, name, location, latitude, longitude)
    SELECT DISTINCT
        artist_id,
        artist_name,
        artist_location,
        artist_latitude,
        artist_longitude
    FROM (
        SELECT 
            artist_id,
            artist_name,
            artist_location,
            artist_latitude,
            artist_longitude,
            ROW_NUMBER() OVER (PARTITION BY artist_id ORDER BY year DESC) AS rn
        FROM staging_songs
        WHERE artist_id IS NOT NULL
    )
    WHERE rn = 1;
""")

time_table_insert = ("""
    INSERT INTO time (start_time, hour, day, week, month, year, weekday)
    SELECT DISTINCT
        start_time,
        EXTRACT(hour FROM start_time) AS hour,
        EXTRACT(day FROM start_time) AS day,
        EXTRACT(week FROM start_time) AS week,
        EXTRACT(month FROM start_time) AS month,
        EXTRACT(year FROM start_time) AS year,
        EXTRACT(dow FROM start_time) AS weekday
    FROM (
        SELECT DISTINCT TIMESTAMP 'epoch' + ts/1000 * INTERVAL '1 second' AS start_time
        FROM staging_events
        WHERE page = 'NextSong'
    );
""")

# QUERY LISTS

create_table_queries = [staging_events_table_create, staging_songs_table_create, songplay_table_create, user_table_create, song_table_create, artist_table_create, time_table_create]
drop_table_queries = [staging_events_table_drop, staging_songs_table_drop, songplay_table_drop, user_table_drop, song_table_drop, artist_table_drop, time_table_drop]
copy_table_queries = [staging_events_copy, staging_songs_copy]
insert_table_queries = [songplay_table_insert, user_table_insert, song_table_insert, artist_table_insert, time_table_insert]
