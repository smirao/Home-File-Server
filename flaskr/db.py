import sqlite3
import hashlib
from pathlib import Path
import os

class TableManager:

  def __init__(self, database):
    if database.split(".")[-1] != "db":
      raise ValueError("database must be a .db file")
      
    if not Path(database).exists():
      open(database, "w").close()
      
    self.connection = sqlite3.connect(database)
    self.cursor = self.connection.cursor()
    
  def __del__(self):
    self.connection.close()

  def build_users_table(self):
    query = """
    CREATE TABLE IF NOT EXISTS Users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT NOT NULL,
      password_hash TEXT NOT NULL,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    self.cursor.execute(query)
    self.connection.commit()

  def drop_users_table(self):
    self.cursor.execute("DROP TABLE users;")


  def add_user(self, username, password: str):
    encoded = password.encode("utf-8")
    hashed = hashlib.sha256(encoded)
    password_hash = hashed.hexdigest()

    query = f"""
    INSERT INTO Users (username, password_hash)
    VALUES ('{username}', '{password_hash}');    
    """

    self.cursor.execute(query)
    self.connection.commit()

  def build_file_table(self):

    # NULL parent_directory means @root
    query = """
    CREATE TABLE IF NOT EXISTS Files (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      parent_directory TEXT, 
      filename TEXT NOT NULL,
      file_data BLOB NOT NULL,
      uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    self.cursor.execute(query)
    self.connection.commit()

  def drop_file_table(self):
    self.cursor.execute("DROP TABLE files;")
    self.connection.commit()

  def add_file(self, path, name, directory):
    with open(path, "rb") as f:
      file_data = f.read()

    directory = "NULL" if directory == None else directory

    query = f"""
    INSERT INTO Files (parent_directory, filename, file_data)
    VALUES (?, ?, ?)    
    """

    self.cursor.execute(query, (directory, name, file_data))
    self.connection.commit()

  def build_directory_table(self):

    # NULL parent_directory means @root
    query = """
    CREATE TABLE IF NOT EXISTS Directories (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      directory_name TEXT NOT NULL,
      directory_parent TEXT 
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );
    """

    self.cursor.execute(query)
    self.connection.commit()

  def drop_directory_table(self):
    self.cursor.execute("DROP TABLE directories;")
    self.connection.commit()

  def build_tables(self):
    self.build_users_table()
    self.build_file_table()
    self.build_directory_table()

  def drop_tables(self):
    self.drop_users_table()
    self.drop_file_table()
    self.drop_directory_table()

  def make_query_safe(self, query, tup):
    return self.cursor.execute(query, tup)
  
  def make_query(self, query):
    return list(self.cursor.execute(query))

class UserPrivlagesManager():
  def __init__(self, db):
    self.tm = TableManager(db)

  def user_exists(self, username: str):
    query = "SELECT username FROM Users WHERE username = ?"
    res = self.tm.make_query_safe(query, (username,))
    return list(res) != []
  
  def password_maches(self, username: str, password):
    if not self.user_exists(username):
      return None

    encoded = password.encode("utf-8")
    hashed = hashlib.sha256(encoded)
    password_hash = hashed.hexdigest()

    query = "SELECT username, password_hash FROM Users WHERE username = ?"
    res = self.tm.make_query_safe(query, (username,))
    return list(res)[0][1] == password_hash

  
if __name__== "__main__":
  tm = TableManager("database.db")
  print(tm.make_query("SELECT * FROM Users;"))
  