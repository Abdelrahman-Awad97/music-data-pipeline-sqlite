import sqlite3
import csv
import logging

logging.basicConfig(
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


with sqlite3.connect('musikdb.sqlite3') as conn:
    cur = conn.cursor()

    cur.executescript('''
                        DROP TABLE IF EXISTS Artist; 
                        DROP TABLE IF EXISTS Genre; 
                        DROP TABLE IF EXISTS Album; 
                        DROP TABLE IF EXISTS Track; 

                        CREATE TABLE Artist (
                            id  INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT UNIQUE,
                            name    TEXT UNIQUE
                        );

                        CREATE TABLE Genre (
                            id  INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT UNIQUE,
                            name    TEXT UNIQUE
                        );

                        CREATE TABLE Album (
                            id  INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT UNIQUE,
                            artist_id  INTEGER,
                            title   TEXT UNIQUE
                        );

                        CREATE TABLE Track (
                            id  INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT UNIQUE,
                            title TEXT  UNIQUE,
                            album_id  INTEGER,
                            genre_id  INTEGER,
                            len INTEGER, rating INTEGER, count INTEGER
                        );
    ''')

    file_name = input('Enter the file here: ').strip()
    if len(file_name) < 1:
        file_name = 'tracks.csv'

    with open(file_name,'r',encoding='UTF-8') as f:
        if not f.read().strip():
            print('file is empty')
            exit()
        f.seek(0)

        reader = csv.reader(f)

        for  line_number, line in enumerate(reader, start=1):
            if len(line) < 7:
                raise ValueError(f'Invalid data format in line: {line_number}-{line}')
            
            track_title = line[0]
            artist_name = line[1]
            album_title = line[2]
            genre_name = line[6]

            try:
                length = int(line[3])
                track_rating = int(line[4])
                track_count = int(line[5])
            except ValueError:
                logging.error('Invalid numeric data at line: %s: %s', line_number, line)
                continue
                

            cur.execute('INSERT OR IGNORE INTO Genre (name) VALUES (?)', (genre_name,))
            genre_id = cur.execute('SELECT id FROM Genre WHERE name = ?', (genre_name,)).fetchone()[0]
            # print(genre_id)
            
            cur.execute('INSERT OR IGNORE INTO Artist (name) VALUES (?)', (artist_name,))
            artist_id = cur.execute('SELECT id FROM Artist WHERE name = ?', (artist_name,)).fetchone()[0]
            # print(artist_id)
            
            cur.execute('INSERT OR IGNORE INTO Album (artist_id, title) VALUES (?, ?)', (artist_id, album_title))
            album_id = cur.execute('SELECT id FROM Album WHERE title = ?', (album_title,)).fetchone()[0]
            # print(album_id)

            cur.execute('INSERT OR IGNORE INTO Track (title, album_id, genre_id, len, rating, count) VALUES (?, ?, ?, ?, ?, ?)', (track_title, album_id, genre_id, length, track_rating, track_count))

        j = cur.execute('''
                        SELECT Track.title, Artist.name, Album.title, Genre.name
                        FROM Track JOIN Artist JOIN Album JOIN Genre
                        ON Album.id = Track.album_id AND Genre.id = Track.genre_id AND Artist.id = Album.artist_id
                        ORDER BY Artist.name LIMIT 3
                        ''').fetchall()
        
        if not j:
            logging.error('no data has been retrieved')
        else:
            for row in j:
                print(row)


    