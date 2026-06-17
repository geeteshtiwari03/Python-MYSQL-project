CREATE DATABASE music_recommendation;
USE music_recommendation;

CREATE TABLE Users (
    UserId INT IDENTITY(1,1) PRIMARY KEY,
    UserName VARCHAR(50) NOT NULL
);

CREATE TABLE Songs (
    SongId INT PRIMARY KEY,
    SongName VARCHAR(100) NOT NULL,
    Artist VARCHAR(100),
    Genre VARCHAR(50)
);

CREATE TABLE Ratings (
    RatingId INT IDENTITY(1,1) PRIMARY KEY,
    UserId INT NOT NULL,
    SongId INT NOT NULL,
    Rating INT CHECK (Rating BETWEEN 1 AND 5),

    FOREIGN KEY (UserId) REFERENCES Users(UserId),
    FOREIGN KEY (SongId) REFERENCES Songs(SongId)
);

CREATE TABLE Favorites (
    FavoriteId INT IDENTITY(1,1) PRIMARY KEY,
    UserId INT NOT NULL,
    SongId INT NOT NULL,

    FOREIGN KEY (UserId) REFERENCES Users(UserId),
    FOREIGN KEY (SongId) REFERENCES Songs(SongId)
);
SELECT * FROM Ratings;

select * from Users;

select *from  Songs;

select * from Favorites;