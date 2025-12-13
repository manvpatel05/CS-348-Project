"""
Database Index Migration Script
================================
This script adds performance indexes to the existing database.

Indexes Added:
1. reports.user_id - Speeds up user analytics and "My Reports" filtering
2. reports.item_id - Optimizes Report-Item JOINs
3. reports.report_type - Speeds up lost/found filtering
4. reports.status - Speeds up open/matched/closed filtering
5. items.type - Speeds up category filtering
6. items.color - Speeds up color filtering
7. idx_reports_user_type_status - Composite index for analytics GROUP BY queries

Run this script to apply indexes to an existing database.
"""

from app import app, db
from sqlalchemy import text

def add_indexes():
    """Add indexes to existing database tables"""

    with app.app_context():
        print("Starting index migration...")

        # Check current indexes
        print("\n=== Checking existing indexes ===")
        result = db.session.execute(text("""
            SELECT tablename, indexname
            FROM pg_indexes
            WHERE schemaname = 'public'
            ORDER BY tablename, indexname;
        """))

        print("\nCurrent indexes:")
        for row in result:
            print(f"  {row.tablename}.{row.indexname}")

        print("\n=== Creating new indexes ===")

        # Create indexes if they don't exist
        indexes_to_create = [
            # Reports table indexes
            ("CREATE INDEX IF NOT EXISTS ix_reports_user_id ON reports(user_id);",
             "reports.user_id - Analytics & filtering"),

            ("CREATE INDEX IF NOT EXISTS ix_reports_item_id ON reports(item_id);",
             "reports.item_id - JOIN optimization"),

            ("CREATE INDEX IF NOT EXISTS ix_reports_report_type ON reports(report_type);",
             "reports.report_type - Lost/Found filtering"),

            ("CREATE INDEX IF NOT EXISTS ix_reports_status ON reports(status);",
             "reports.status - Open/Matched/Closed filtering"),

            # Composite index for analytics
            ("CREATE INDEX IF NOT EXISTS idx_reports_user_type_status ON reports(user_id, report_type, status);",
             "reports composite - Analytics GROUP BY optimization"),

            # Items table indexes
            ("CREATE INDEX IF NOT EXISTS ix_items_type ON items(type);",
             "items.type - Category filtering"),

            ("CREATE INDEX IF NOT EXISTS ix_items_color ON items(color);",
             "items.color - Color filtering"),
        ]

        for sql, description in indexes_to_create:
            try:
                print(f"\n✓ Creating: {description}")
                db.session.execute(text(sql))
                db.session.commit()
                print(f"  Success!")
            except Exception as e:
                print(f"  Error: {e}")
                db.session.rollback()

        # Show updated indexes
        print("\n=== Updated index list ===")
        result = db.session.execute(text("""
            SELECT tablename, indexname
            FROM pg_indexes
            WHERE schemaname = 'public'
            AND tablename IN ('reports', 'items', 'matches', 'users')
            ORDER BY tablename, indexname;
        """))

        print("\nAll indexes after migration:")
        current_table = None
        for row in result:
            if current_table != row.tablename:
                current_table = row.tablename
                print(f"\n{current_table}:")
            print(f"  - {row.indexname}")

        # Analyze tables for query planner
        print("\n=== Analyzing tables ===")
        tables = ['reports', 'items', 'matches', 'users']
        for table in tables:
            print(f"Analyzing {table}...")
            db.session.execute(text(f"ANALYZE {table};"))
        db.session.commit()

        print("\n✅ Index migration completed successfully!")
        print("\nNext steps:")
        print("1. Test your queries to verify performance improvement")
        print("2. Use EXPLAIN ANALYZE to see index usage")
        print("3. Monitor query performance in production")

if __name__ == '__main__':
    print("=" * 60)
    print("DATABASE INDEX MIGRATION")
    print("=" * 60)

    response = input("\nThis will add indexes to your database. Continue? (yes/no): ")

    if response.lower() in ['yes', 'y']:
        add_indexes()
    else:
        print("Migration cancelled.")
