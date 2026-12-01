"""Find database candidates for curated WAYGO landmarks."""

import psycopg

from scripts.import_pois import DATABASE_URL


LANDMARK_SEARCHES = {
    "台北101": ["101"],
    "象山": ["象山"],
    "大稻埕": ["大稻埕"],
    "臺北市立動物園": ["動物園"],
    "中正紀念堂": ["中正紀念堂"],
    "艋舺龍山寺": ["龍山寺"],
    "西門町": ["西門町", "西門紅樓"],
    "國立故宮博物院": ["故宮"],
    "士林夜市": ["士林夜市"],
    "北投溫泉": ["北投溫泉博物館"],
    "饒河街觀光夜市": ["饒河"],
    "大安森林公園": ["大安森林公園"],
    "華山文創園區": ["華山"],
    "松山文創園區": ["松山文創", "松菸"],
    "圓山花博公園": ["花博", "圓山公園"],
    "淡江大橋": ["淡江大橋"],
    "淡水老街": ["淡水老街"],
    "九份老街": ["九份老街", "基山街"],
    "十分老街": ["十分老街"],
    "野柳地質公園": ["野柳"],
    "鶯歌老街": ["鶯歌老街", "陶瓷老街"],
    "林本源園邸": ["林本源", "林家花園"],
    "三峽老街": ["三峽老街"],
    "淡水漁人碼頭": ["漁人碼頭", "情人橋"],
    "新北大都會公園": ["大都會公園", "幸福水漾"],
}


def find_landmark_pois():
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cursor:

            for landmark, keywords in LANDMARK_SEARCHES.items():
                print(f"\n=== {landmark} ===")

                patterns = [
                    f"%{keyword}%"
                    for keyword in keywords
                ]

                cursor.execute(
                    """
                    SELECT
                        id,
                        osm_id,
                        name,
                        category,
                        latitude,
                        longitude
                    FROM pois
                    WHERE name ILIKE ANY(%s)
                    ORDER BY id
                    """,
                    (patterns,),
                )

                rows = cursor.fetchall()

                if not rows:
                    print("No matching POI found.")
                    continue

                for row in rows:
                    print(
                        f"ID: {row[0]} | "
                        f"OSM: {row[1]} | "
                        f"{row[2]} | "
                        f"{row[3]} | "
                        f"{row[4]}, {row[5]}"
                    )

    print("\nLandmark search: COMPLETE")


if __name__ == "__main__":
    find_landmark_pois()