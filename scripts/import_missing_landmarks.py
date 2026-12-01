"""Import manually curated OSM landmarks into WAYGO."""

import psycopg

from scripts.import_pois import DATABASE_URL


LANDMARKS = [
    (
        "way/198401479",
        "艋舺龍山寺",
        25.0372759,
        121.4998814,
        "attraction",
        "Mo-Su 06:00-22:00",
    ),
    (
        "way/222080307",
        "西門紅樓",
        25.0421266,
        121.5065048,
        "attraction",
        "Tu-Su 11:00-21:30",
    ),
]


def import_missing_landmarks():

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            # Insert curated landmarks without creating duplicates.
            cursor.executemany(
                """
                INSERT INTO pois (
                    osm_id,
                    name,
                    latitude,
                    longitude,
                    category,
                    opening_hours
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (osm_id) DO NOTHING
                """,
                LANDMARKS,
            )

            print(f"New landmarks imported: {cursor.rowcount}")

            # Retrieve the database IDs for landmark configuration.
            cursor.execute(
                """
                SELECT id, osm_id, name, opening_hours
                FROM pois
                WHERE osm_id = ANY(%s)
                ORDER BY id
                """,
                ([landmark[0] for landmark in LANDMARKS],),
            )

            for row in cursor.fetchall():
                print(row)

            cursor.execute("SELECT COUNT(*) FROM pois")
            print(f"Total database POIs: {cursor.fetchone()[0]}")

    print("Landmark import: COMPLETE")


if __name__ == "__main__":
    import_missing_landmarks()