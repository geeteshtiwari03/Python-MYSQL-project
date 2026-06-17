import customtkinter as ctk
from tkinter import messagebox

from db import *

current_user_id = None
app = ctk.CTk()
user_dict = {}
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

title = ctk.CTkLabel(
    app,
    text="🎧 Music Recommender 🎧",
    font=("Segoe UI", 34, "bold"),
    text_color="#1DB954"
)

# FUNCTIONS

def add_user():

    name = user_entry.get()

    if not name:
        messagebox.showerror("Error", "Enter User Name")
        return

    cursor.execute(
        "INSERT INTO Users(UserName) VALUES (?)",
        (name,)
    )

    conn.commit()

    user_entry.delete(0, "end")

    messagebox.showinfo(
        "Success",
        "User Added Successfully"
    )
    load_users()

def login_user():

    global current_user_id

    selected_user = user_dropdown.get()

    current_user_id = user_dict[selected_user]

    messagebox.showinfo(
        "Login",
        f"{selected_user} Logged In Successfully"
    )

def show_songs():

    genre = genre_option.get()

    songs_box.delete("1.0", "end")

    cursor.execute(
        """
        SELECT SongId, SongName, Artist, Popularity
        FROM Songs
        WHERE Genre = ?
        ORDER BY Popularity DESC
        """,
        (genre,)
    )

    songs = cursor.fetchall()

    for song in songs:

        songs_box.insert(
            "end",
            f"{song[0]} | {song[1]} | {song[2]} | Popularity: {song[3]}\n"
        )

def search_song():

    song_name = search_entry.get()

    if not song_name.strip():

        messagebox.showerror(
            "Error",
            "Enter Song Name"
        )

        return

    songs_box.delete("1.0", "end")

    search_type = search_type_option.get()

    if search_type == "Song":

        cursor.execute(
        """
        SELECT SongId, SongName, Artist, Popularity
        FROM Songs
        WHERE SongName LIKE ?
        ORDER BY Popularity DESC
        """,
        (f"%{song_name}%",)
    )

    else:

        cursor.execute(
        """
        SELECT SongId, SongName, Artist, Popularity
        FROM Songs
        WHERE Artist LIKE ?
        ORDER BY Popularity DESC
        """,
        (f"%{song_name}%",)
    )

    songs = cursor.fetchall()

    if not songs:

        songs_box.insert(
            "end",
            "No songs found."
        )

        return

    for song in songs:

        songs_box.insert(
            "end",
            f"{song[0]} | {song[1]} | {song[2]} | Popularity: {song[3]}\n"
        )


def rate_song():

    try:

        global current_user_id

        if current_user_id is None:

            messagebox.showerror(
                "Error",
                "Please Login First"
            )

            return

        user_id = current_user_id
        song_id = int(rate_song_entry.get())
        rating = int(rate_entry.get())

        if rating < 1 or rating > 5:

            messagebox.showerror(
        "Error",
        "Rating must be between 1 and 5"
    )

            return

        cursor.execute(
            """
            SELECT RatingId
            FROM Ratings
            WHERE UserId = ?
            AND SongId = ?
            """,
            (user_id, song_id)
        )

        existing_rating = cursor.fetchone()

        if existing_rating:

            cursor.execute(
                """
                UPDATE Ratings
                SET Rating = ?
                WHERE UserId = ?
                AND SongId = ?
                """,
                (rating, user_id, song_id)
            )

            messagebox.showinfo(
                "Updated",
                "Rating Updated Successfully"
            )

        else:

            cursor.execute(
                """
                INSERT INTO Ratings
                (UserId, SongId, Rating)
                VALUES (?, ?, ?)
                """,
                (user_id, song_id, rating)
            )

            messagebox.showinfo(
                "Success",
                "Rating Saved Successfully"
            )

        conn.commit()

        show_recommendations(song_id, rating)

    except Exception as e:

        messagebox.showerror(
            "Error",
            str(e)
        )

          

def show_recommendations(song_id, rating):

    top = ctk.CTkToplevel(app)
    top.title("Recommended Songs")
    top.geometry("1000x700")
    top.focus()

    textbox = ctk.CTkTextbox(top)
    textbox.pack(fill="both", expand=True, padx=10, pady=10)

    if rating >= 4:

        cursor.execute(
            """
            SELECT Genre
            FROM Songs
            WHERE SongId = ?
            """,
            (song_id,)
        )

        result = cursor.fetchone()

        if not result:
            textbox.insert("end", "Song Not Found")
            return

        genre = result[0]

        textbox.insert(
            "end",
            f"\n===== TOP 20 {genre.upper()} SONGS =====\n\n"
        )

        cursor.execute(
            """
            SELECT TOP 20
            SongName,
            Artist,
            Popularity
            FROM Songs
            WHERE Genre = ?
            ORDER BY Popularity DESC
            """,
            (genre,)
        )

        songs = cursor.fetchall()

        for song in songs:
            textbox.insert(
                "end",
                f"{song[0]} - {song[1]} (Popularity: {song[2]})\n"
            )

    else:

        genres = [
            "romantic",
            "punjabi",
            "pop",
            "rock",
            "hip-hop"
        ]

        textbox.insert(
            "end",
            "Rating below 4\nShowing Top 5 Songs From Every Genre\n\n"
        )

        for genre in genres:

            textbox.insert(
                "end",
                f"\n===== {genre.upper()} =====\n"
            )

            cursor.execute(
                """
                SELECT TOP 5
                SongName,
                Artist,
                Popularity
                FROM Songs
                WHERE Genre = ?
                ORDER BY Popularity DESC
                """,
                (genre,)
            )

            songs = cursor.fetchall()

            for song in songs:
                textbox.insert(
                    "end",
                    f"{song[0]} - {song[1]} (Popularity: {song[2]})\n"
                )  
                
def show_my_ratings():

    global current_user_id

    if current_user_id is None:

        messagebox.showerror(
            "Error",
            "Please Login First"
        )

        return

    top = ctk.CTkToplevel(app)
    top.title("My Ratings")
    top.geometry("800x600")

    textbox = ctk.CTkTextbox(top)
    textbox.pack(fill="both", expand=True, padx=10, pady=10)

    cursor.execute(
        """
        SELECT s.SongName,
               s.Artist,
               r.Rating
        FROM Ratings r
        JOIN Songs s
        ON r.SongId = s.SongId
        WHERE r.UserId = ?
        ORDER BY r.Rating DESC
        """,
        (current_user_id,)
    )

    ratings = cursor.fetchall()

    if not ratings:

        textbox.insert(
            "end",
            "No Ratings Found."
        )

        return

    for row in ratings:

        textbox.insert(
            "end",
            f"{row[0]} - {row[1]} ⭐ {row[2]}\n"
        )                      

def load_users():

    cursor.execute("""
        SELECT UserId, UserName
        FROM Users
    """)

    users = cursor.fetchall()

    user_dict.clear()

    names = []

    for user in users:

        user_dict[user[1]] = user[0]
        names.append(user[1])

    user_dropdown.configure(values=names)

    if names:
        user_dropdown.set(names[0])

def show_trending_songs():

    top = ctk.CTkToplevel(app)
    top.title("Trending Songs")
    top.geometry("800x600")

    textbox = ctk.CTkTextbox(top)
    textbox.pack(fill="both", expand=True, padx=10, pady=10)

    cursor.execute(
        """
        SELECT TOP 10
        SongName,
        Artist,
        Popularity
        FROM Songs
        ORDER BY Popularity DESC
        """
    )

    songs = cursor.fetchall()

    for i, song in enumerate(songs, start=1):

        textbox.insert(
            "end",
            f"{i}. {song[0]} - {song[1]} (Popularity: {song[2]})\n"
        )

def add_to_favorites():

    global current_user_id

    if current_user_id is None:

        messagebox.showerror(
            "Error",
            "Please Login First"
        )

        return

    song_id = int(rate_song_entry.get())

    cursor.execute(
        """
        SELECT *
        FROM Favorites
        WHERE UserId = ?
        AND SongId = ?
        """,
        (current_user_id, song_id)
    )

    if cursor.fetchone():

        messagebox.showinfo(
            "Info",
            "Song already in favorites"
        )

        return

    cursor.execute(
        """
        INSERT INTO Favorites(UserId, SongId)
        VALUES (?, ?)
        """,
        (current_user_id, song_id)
    )

    conn.commit()

    messagebox.showinfo(
        "Success",
        "Added to Favorites ❤️"
    )

def show_favorites():

    global current_user_id

    if current_user_id is None:

        messagebox.showerror(
            "Error",
            "Please Login First"
        )

        return

    top = ctk.CTkToplevel(app)
    top.title("My Favorites ❤️")
    top.geometry("800x600")

    textbox = ctk.CTkTextbox(top)
    textbox.pack(fill="both", expand=True, padx=10, pady=10)

    cursor.execute(
        """
        SELECT s.SongName,
               s.Artist,
               s.Genre
        FROM Favorites f
        JOIN Songs s
        ON f.SongId = s.SongId
        WHERE f.UserId = ?
        """,
        (current_user_id,)
    )

    favorites = cursor.fetchall()

    if not favorites:

        textbox.insert(
            "end",
            "No Favorite Songs Found."
        )

        return

    for song in favorites:

        textbox.insert(
            "end",
            f"{song[0]} - {song[1]} ({song[2]}) ❤️\n"
        )

def show_top_rated_chart():

    import matplotlib.pyplot as plt

    cursor.execute(
        """
        SELECT TOP 10
        s.SongName,
        AVG(CAST(r.Rating AS FLOAT)) AS AvgRating
        FROM Ratings r
        JOIN Songs s
        ON r.SongId = s.SongId
        GROUP BY s.SongName
        ORDER BY AvgRating DESC
        """
    )

    data = cursor.fetchall()

    if not data:

        messagebox.showerror(
            "Error",
            "No Ratings Available"
        )
        return

    songs = [row[0] for row in data]
    ratings = [row[1] for row in data]

    plt.figure(figsize=(10, 6))
    plt.barh(songs, ratings)

    plt.title("Top Rated Songs")
    plt.xlabel("Average Rating")
    plt.ylabel("Songs")

    plt.tight_layout()
    plt.show()        

def show_dashboard():

    global current_user_id

    if current_user_id is None:

        messagebox.showerror(
            "Error",
            "Please Login First"
        )

        return

    top = ctk.CTkToplevel(app)
    top.title("Dashboard")
    top.geometry("1000x700")

    textbox = ctk.CTkTextbox(top)
    textbox.pack(fill="both", expand=True, padx=10, pady=10)

# My Ratings

    textbox.insert(
        "end",
        "\n========== MY RATINGS ==========\n\n"
    )

    cursor.execute(
        """
        SELECT s.SongName,
               r.Rating
        FROM Ratings r
        JOIN Songs s
        ON r.SongId = s.SongId
        WHERE r.UserId = ?
        """,
        (current_user_id,)
    )

    ratings = cursor.fetchall()

    if ratings:

        for row in ratings:

            textbox.insert(
                "end",
                f"{row[0]} ⭐ {row[1]}\n"
            )

    else:

        textbox.insert(
            "end",
            "No Ratings Found\n"
        )

# My Favorites

    textbox.insert(
        "end",
        "\n\n========== MY FAVORITES ==========\n\n"
    )

    cursor.execute(
        """
        SELECT s.SongName,
               s.Artist
        FROM Favorites f
        JOIN Songs s
        ON f.SongId = s.SongId
        WHERE f.UserId = ?
        """,
        (current_user_id,)
    )

    favorites = cursor.fetchall()

    if favorites:

        for row in favorites:

            textbox.insert(
                "end",
                f"{row[0]} - {row[1]} ❤️\n"
            )

    else:

        textbox.insert(
            "end",
            "No Favorites Found\n"
        )

#Trending Songs

    textbox.insert(
        "end",
        "\n\n========== TRENDING SONGS ==========\n\n"
    )

    cursor.execute(
        """
        SELECT TOP 5
        SongName,
        Artist,
        Popularity
        FROM Songs
        ORDER BY Popularity DESC
        """
    )

    trending = cursor.fetchall()

    for i, song in enumerate(trending, start=1):

        textbox.insert(
            "end",
            f"{i}. {song[0]} - {song[1]} ({song[2]})\n"
        )

#Analytics

    textbox.insert(
        "end",
        "\n\n========== ANALYTICS ==========\n\n"
    )

    cursor.execute(
        "SELECT COUNT(*) FROM Users"
    )
    total_users = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM Songs"
    )
    total_songs = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM Ratings"
    )
    total_ratings = cursor.fetchone()[0]

    textbox.insert(
        "end",
        f"""
👤 Total Users : {total_users}

🎵 Total Songs : {total_songs}

⭐ Total Ratings : {total_ratings}
"""
    )

def show_analytics_chart():

    import matplotlib.pyplot as plt

    cursor.execute(
        """
        SELECT TOP 10
        s.SongName,
        AVG(CAST(r.Rating AS FLOAT)) AS AvgRating
        FROM Ratings r
        JOIN Songs s
        ON r.SongId = s.SongId
        GROUP BY s.SongName
        HAVING COUNT(*) >= 1
        ORDER BY AvgRating DESC
        """
    )

    data = cursor.fetchall()

    if not data:

        messagebox.showerror(
            "Error",
            "No Ratings Available"
        )

        return

    songs = [row[0] for row in data]
    ratings = [float(row[1]) for row in data]

    plt.figure(figsize=(10, 6))

    plt.barh(songs, ratings)

    plt.title("Top Rated Songs")
    plt.xlabel("Average Rating")
    plt.xlim(0, 5)
    plt.ylabel("Songs")

    plt.tight_layout()
    plt.show()    

#Title

title = ctk.CTkLabel(
    app,
    text="🎵 Music Recommendation System",
    font=("Arial", 30, "bold")
)

title.pack(pady=20)

# Adding User

user_frame = ctk.CTkFrame(app, corner_radius=15)
user_frame.pack(padx=20, pady=10, fill="x")

center_user = ctk.CTkFrame(user_frame, fg_color="transparent")
center_user.pack(pady=10)

user_entry = ctk.CTkEntry(
    center_user,
    width=350,
    height=40,
    placeholder_text="Enter User Name"
)
user_entry.pack(side="left", padx=10)

ctk.CTkButton(
    center_user,
    text="Add User",
    command=add_user,
    fg_color="#1DB954",
    hover_color="#169c46",
    corner_radius=12,
    width=150,
    height=40
).pack(side="left", padx=10)

#Login User

login_frame = ctk.CTkFrame(app, corner_radius=15)
login_frame.pack(padx=20, pady=10, fill="x")

center_login = ctk.CTkFrame(
    login_frame,
    fg_color="transparent"
)
center_login.pack(pady=10)

user_dropdown = ctk.CTkOptionMenu(
    center_login,
    values=["No Users"],
    width=250
)

user_dropdown.pack(side="left", padx=10)

ctk.CTkButton(
    center_login,
    text="Login",
    command=login_user,
    fg_color="#3B82F6",
    hover_color="#2563EB",
    corner_radius=12,
    width=150,
    height=40
).pack(side="left", padx=10)

#Show Songs

songs_frame = ctk.CTkFrame(app, corner_radius=15)
songs_frame.pack(padx=20, pady=10, fill="x")

center_songs = ctk.CTkFrame(songs_frame, fg_color="transparent")
center_songs.pack(pady=10)

search_entry = ctk.CTkEntry(
    center_songs,
    width=250,
    placeholder_text="Search Song"
)

search_entry.pack(side="left", padx=10)

ctk.CTkButton(
    center_songs,
    text="Search",
    command=search_song,
    fg_color="#3B82F6",
    hover_color="#2563EB",
    corner_radius=12,
    width=120,
    height=40
).pack(side="left", padx=10)

search_type_option = ctk.CTkOptionMenu(
    center_songs,
    values=["Song", "Artist"],
    width=120
)

search_type_option.pack(side="left", padx=10)

genre_option = ctk.CTkOptionMenu(
    center_songs,
    values=[
        "romantic",
        "punjabi",
        "pop",
        "rock",
        "hip-hop"
    ],
    width=200
)

genre_option.pack(side="left", padx=10)

ctk.CTkButton(
    center_songs,
    text="Show Songs",
    command=show_songs,
    fg_color="#1DB954",
    hover_color="#169c46",
    corner_radius=12,
    width=150,
    height=40
).pack(side="left", padx=10)

songs_box = ctk.CTkTextbox(
    songs_frame,
    height=250,
    font=("Consolas", 14)
)

songs_box.pack(
    padx=20,
    pady=10,
    fill="both",
    expand=True
)

#Rate Songs

rate_frame = ctk.CTkFrame(app, corner_radius=15)
rate_frame.pack(padx=20, pady=10, fill="x")

center_rate = ctk.CTkFrame(rate_frame, fg_color="transparent")
center_rate.pack(pady=10)



rate_song_entry = ctk.CTkEntry(
    center_rate,
    width=120,
    placeholder_text="Song ID"
)
rate_song_entry.pack(side="left", padx=5)

rate_entry = ctk.CTkEntry(
    center_rate,
    width=120,
    placeholder_text="Rating"
)
rate_entry.pack(side="left", padx=5)

ctk.CTkButton(
    center_rate,
    text="Submit Rating",
    command=rate_song,
    fg_color="#1DB954",
    hover_color="#169c46",
    corner_radius=12,
    width=180,
    height=40
).pack(side="left", padx=10)

ctk.CTkButton(
    center_rate,
    text="❤️ Add Favorite",
    command=add_to_favorites,
    fg_color="#EC4899",
    hover_color="#DB2777",
    corner_radius=12,
    width=180,
    height=40
).pack(side="left", padx=10)

ctk.CTkButton(
    center_rate,
    text="📊 Dashboard",
    command=show_dashboard,
    fg_color="#06B6D4",
    hover_color="#0891B2",
    corner_radius=12,
    width=180,
    height=40
).pack(side="left", padx=10)

ctk.CTkButton(
    center_rate,
    text="📈 Analytics Chart",
    command=show_analytics_chart,
    fg_color="#8B5CF6",
    hover_color="#7C3AED",
    corner_radius=12,
    width=180,
    height=40
).pack(side="left", padx=10)

load_users()
app.mainloop()