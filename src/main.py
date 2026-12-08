from sqlite import db_helper
from UI import GUI


if __name__ == "__main__":
    database_path = db_helper.get_database_path()
    db_helper.create_tables(database_path)
    db_helper.create_indexes(database_path)
    GUI.UI(database_path)
