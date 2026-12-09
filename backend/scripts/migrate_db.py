#!/usr/bin/env python
"""
Database migration script for switching from SQLite to PostgreSQL/MySQL.
Run this after setting up the target database and updating .env

Usage:
    python scripts/migrate_db.py --target postgresql
    python scripts/migrate_db.py --target mysql
"""
import argparse
import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.config import settings
from app.database import Base, sync_engine
from app.models import *  # Import all models to register them


def migrate_sqlite_to_postgresql():
    """Migrate data from SQLite to PostgreSQL."""
    print("Migrating from SQLite to PostgreSQL...")
    
    # Source: SQLite
    sqlite_url = "sqlite:///./cois.db"
    sqlite_engine = create_engine(sqlite_url)
    SqliteSession = sessionmaker(bind=sqlite_engine)
    
    # Target: PostgreSQL (from settings)
    pg_url = settings.SYNC_DATABASE_URL
    if not pg_url.startswith("postgresql"):
        raise ValueError("Target DATABASE_URL must be PostgreSQL for this migration")
    
    pg_engine = create_engine(pg_url)
    PgSession = sessionmaker(bind=pg_engine)
    
    # Create tables in PostgreSQL
    Base.metadata.create_all(bind=pg_engine)
    
    # Get all tables in order (respecting foreign keys)
    tables = Base.metadata.sorted_tables
    
    sqlite_session = SqliteSession()
    pg_session = PgSession()
    
    try:
        for table in tables:
            table_name = table.name
            print(f"  Migrating {table_name}...")
            
            # Get data from SQLite
            rows = sqlite_session.execute(text(f"SELECT * FROM {table_name}")).fetchall()
            columns = [c.name for c in table.columns]
            
            if not rows:
                print(f"    No data to migrate")
                continue
            
            # Insert into PostgreSQL
            for row in rows:
                values = dict(zip(columns, row))
                # Handle SQLite-specific types
                placeholders = ", ".join([f":{c}" for c in columns])
                cols = ", ".join(columns)
                pg_session.execute(
                    text(f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders}) ON CONFLICT DO NOTHING"),
                    values
                )
            
            pg_session.commit()
            print(f"    Migrated {len(rows)} rows")
        
        print("Migration completed successfully!")
        
    except Exception as e:
        pg_session.rollback()
        print(f"Migration failed: {e}")
        raise
    finally:
        sqlite_session.close()
        pg_session.close()


def migrate_sqlite_to_mysql():
    """Migrate data from SQLite to MySQL."""
    print("Migrating from SQLite to MySQL...")
    
    # Source: SQLite
    sqlite_url = "sqlite:///./cois.db"
    sqlite_engine = create_engine(sqlite_url)
    SqliteSession = sessionmaker(bind=sqlite_engine)
    
    # Target: MySQL (from settings)
    mysql_url = settings.SYNC_DATABASE_URL
    if not mysql_url.startswith("mysql"):
        raise ValueError("Target DATABASE_URL must be MySQL for this migration")
    
    mysql_engine = create_engine(mysql_url)
    MysqlSession = sessionmaker(bind=mysql_engine)
    
    # Create tables in MySQL
    Base.metadata.create_all(bind=mysql_engine)
    
    tables = Base.metadata.sorted_tables
    
    sqlite_session = SqliteSession()
    mysql_session = MysqlSession()
    
    try:
        for table in tables:
            table_name = table.name
            print(f"  Migrating {table_name}...")
            
            rows = sqlite_session.execute(text(f"SELECT * FROM {table_name}")).fetchall()
            columns = [c.name for c in table.columns]
            
            if not rows:
                print(f"    No data to migrate")
                continue
            
            for row in rows:
                values = dict(zip(columns, row))
                placeholders = ", ".join([f":{c}" for c in columns])
                cols = ", ".join(columns)
                mysql_session.execute(
                    text(f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {', '.join([f'{c}=VALUES({c})' for c in columns])}"),
                    values
                )
            
            mysql_session.commit()
            print(f"    Migrated {len(rows)} rows")
        
        print("Migration completed successfully!")
        
    except Exception as e:
        mysql_session.rollback()
        print(f"Migration failed: {e}")
        raise
    finally:
        sqlite_session.close()
        mysql_session.close()


def main():
    parser = argparse.ArgumentParser(description="Migrate COIS database")
    parser.add_argument("--target", choices=["postgresql", "mysql"], required=True,
                        help="Target database type")
    parser.add_argument("--source", default="sqlite", help="Source database (default: sqlite)")
    
    args = parser.parse_args()
    
    if args.source != "sqlite":
        raise ValueError("Only SQLite source is currently supported")
    
    if args.target == "postgresql":
        migrate_sqlite_to_postgresql()
    elif args.target == "mysql":
        migrate_sqlite_to_mysql()


if __name__ == "__main__":
    main()