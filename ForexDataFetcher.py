import pandas as pd
import time
import os
from datetime import datetime, timedelta
from polygon import RESTClient
from config import API_KEY

# --- תצורה ראשית ---


# רשימת צמדי המטבעות למשיכה
# הפורמט של Polygon הוא C:XXXYYY, למשל C:EURUSD
CURRENCY_PAIRS = [
    'C:EURUSD',
    'C:GBPUSD',
    'C:USDILS',
]

YEARS_OF_DATA = 3

# המתנה ארוכה יותר בין קריאות כדי לעמוד במגבלת ה-5 קריאות לדקה
API_CALL_DELAY = 13


# --------------------

def fetch_polygon_data(client, ticker, start_date, end_date):
    """
    מושך נתוני דקה עבור צמד מטבעות בטווח תאריכים מ-Polygon.io.
    """
    all_aggs = []
    try:
        # הפונקציה get_aggs מושכת את כל הנתונים בטווח הנתון (עד 50,000 רשומות)
        aggs = client.get_aggs(
            ticker=ticker,
            multiplier=1,
            timespan="minute",
            from_=start_date.strftime('%Y-%m-%d'),
            to=end_date.strftime('%Y-%m-%d'),
            limit=50000  # המגבלה המקסימלית
        )

        if aggs:
            all_aggs.extend(aggs)

            # אם קיבלנו 50,000, ייתכן שיש עוד נתונים. נצטרך לולאה חכמה יותר.
            # לבינתיים, זה ייתן לנו חבילה גדולה מאוד של נתונים.
            # עבור 3 שנים, כנראה שנצטרך למשוך בחלקים קטנים יותר.
            print(f"    -> נמשכו {len(aggs)} רשומות.")

    except Exception as e:
        print(f"    [!] אירעה שגיאה בבקשה ל-Polygon.io: {e}")
        return None

    return all_aggs


def main():
    if "YOUR_POLYGON_API_KEY" in API_KEY:
        print("!!! שגיאה: יש לעדכן את מפתח ה-API של Polygon.io בקובץ הסקריפט !!!")
        return

    client = RESTClient(api_key=API_KEY)

    output_dir = "forex_data_polygon"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Polygon.io מאפשר משיכה של עד שנתיים אחורה בחינם. נבקש שנתיים.
    years_to_fetch = min(YEARS_OF_DATA, 2)
    print(f"!!! הודעה: ה-API החינמי של Polygon.io מאפשר משיכת נתונים של עד שנתיים אחורה.")

    end_time = datetime.now()
    start_time = end_time - timedelta(days=years_to_fetch * 365)

    print(f"\nמתחיל תהליך משיכת נתונים עבור {len(CURRENCY_PAIRS)} צמדי מטבעות...")

    for pair in CURRENCY_PAIRS:
        print(f"\n--- מתחיל לעבד את הצמד: {pair} ---")

        # נמשוך את הנתונים בחלקים של 30 יום כדי לעקוף מגבלות
        all_records_for_pair = []
        current_start = start_time

        while current_start < end_time:
            current_end = current_start + timedelta(days=29)
            if current_end > end_time:
                current_end = end_time

            print(f"  -> מושך נתונים מ-{current_start.strftime('%Y-%m-%d')} עד {current_end.strftime('%Y-%m-%d')}")

            records = fetch_polygon_data(client, pair, current_start, current_end)
            if records:
                all_records_for_pair.extend(records)

            time.sleep(API_CALL_DELAY)  # המתנה בין כל קריאה
            current_start += timedelta(days=30)

        if not all_records_for_pair:
            print(f"[!] לא נמצאו נתונים עבור הצמד {pair}. מדלג.")
            continue

        print(f"  -> סה\"כ נמשכו {len(all_records_for_pair)} רשומות דקה עבור {pair}.")
        print(f"  -> מעבד ושומר את הנתונים...")

        df = pd.DataFrame([agg.__dict__ for agg in all_records_for_pair])

        # המרת חותמת הזמן (שהיא בננו-שניות) ל-datetime
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.drop(columns=['timestamp'], inplace=True)

        df = df.sort_values(by='datetime', ascending=True)
        df = df.drop_duplicates(subset='datetime', keep='first')
        df.set_index('datetime', inplace=True)

        output_filename = os.path.join(output_dir, f"{pair.replace('C:', '')}_1min_data_{years_to_fetch}y.csv")
        df.to_csv(output_filename)

        print(f"  [v] הצלחה! הנתונים עבור {pair} נשמרו בקובץ: {output_filename}")

    print("\n--- כל הנתונים ההיסטוריים נמשכו בהצלחה! ---")


if __name__ == "__main__":
    main()