import psycopg2
import psycopg2.extras
from contextlib import contextmanager
import os
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv(
    "DB_URL", "postgresql://killuahlp:624203@localhost:9746/otaku_hub")

if not DB_URL:
    raise RuntimeError("DB_URL environment variable must be set!")


@contextmanager
def get_conn():
    conn = psycopg2.connect(
        DB_URL, cursor_factory=psycopg2.extras.RealDictCursor
    )
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id              SERIAL PRIMARY KEY,
                username        VARCHAR(50)  UNIQUE NOT NULL,
                email           VARCHAR(100) UNIQUE NOT NULL,
                password        VARCHAR(255) NOT NULL,
                profile_picture VARCHAR(255),
                bio             TEXT,
                favorite_genre  VARCHAR(50),
                country         VARCHAR(50),
                is_active       BOOLEAN DEFAULT TRUE,
                created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS anime_list (
                id               SERIAL PRIMARY KEY,
                user_id          INT REFERENCES users(id),
                title            VARCHAR(200) NOT NULL,
                genre            VARCHAR(50) NOT NULL,
                episode_watched  INT DEFAULT 0,
                status           VARCHAR(20),
                rating           FLOAT,
                review           TEXT
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS manga_list (
                id               SERIAL PRIMARY KEY,
                user_id          INT REFERENCES users(id),
                title            VARCHAR(200),
                genre            VARCHAR(50),
                chapter_read     INT DEFAULT 0,
                status           VARCHAR(20),
                review           TEXT
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS vtubers (
                id                  SERIAL PRIMARY KEY,
                user_id             INT REFERENCES users(id),
                name                VARCHAR(100),
                gender              VARCHAR(50),
                agency              VARCHAR(100),
                is_favourite        BOOLEAN DEFAULT FALSE,
                rank                INTEGER,
                debut_date          DATE,
                graduation_date     DATE,
                primary_language    CHAR(5),
                youtube_channel_id  VARCHAR(50),
                twitter_handle      VARCHAR(50),
                notes               TEXT
            )
        """)

        print("All the Tables Initialized Successfully!")


if __name__ == "__main__":
    init_db()
