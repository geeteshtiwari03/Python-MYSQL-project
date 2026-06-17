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

INSERT INTO Songs (SongId, SongName, Artist, Genre)
VALUES
(1,'Shape of You', 'Ed Sheeran', 'Pop'),
(2,'Blinding Lights', 'The Weeknd', 'Pop'),
(3,'Believer', 'Imagine Dragons', 'Rock'),
(4,'Radioactive', 'Imagine Dragons', 'Rock'),
(5,'Perfect', 'Ed Sheeran', 'Romantic'),
(6,'Tum Hi Ho', 'Arijit Singh', 'Romantic');

SELECT * FROM Ratings;

select * from Users;

select *from  Songs;

select * from Favorites;