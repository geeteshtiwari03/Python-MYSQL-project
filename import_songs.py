import pandas as pd
from db import *

df = pd.read_csv("songs.csv")

print("Rows Found:", len(df))

for _, row in df.iterrows():
    cursor.execute(
        """
        INSERT INTO Songs
        (SongName, Artist, Genre, Popularity)
        VALUES (?, ?, ?, ?)
        """,
        (
            str(row["track_name"]),
            str(row["artists"]),
            str(row["track_genre"]),
            int(row["popularity"])
        )
    )

conn.commit()

print("Songs imported successfully")