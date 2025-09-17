import pandas as pd
import time
import os
from datetime import datetime, timedelta
from polygon import RESTClient
import csv
from config import API_KEY

# --- תצורה ראשית ---
DATA_DIR = "forex_data_polygon"


# --------------------

# ----- פונקציות מהסקריפט המקורי -----
def get_last_date_in_file(filepath):
    try:
        df = pd.read_csv(filepath, usecols=['datetime'], parse_dates=['datetime'])
        if not df.empty:
            return df['datetime'].max().date()
        return None
    except (IOError, IndexError):
        return None


def fetch_daily_candles(client, ticker, date_to_fetch):
    date_str = date_to_fetch.strftime('%Y-%m-%d')
    print(f"    -> מושך את כל הנתונים עבור תאריך: {date_str}")
    try:
        aggs = client.get_aggs(
            ticker=ticker, multiplier=1, timespan="minute",
            from_=date_str, to=date_str, limit=50000
        )
        return aggs
    except Exception as e:
        if "doesn't include this data" in str(e):
            print(f"    [!] שגיאה: התוכנית החינמית לא מאפשרת גישה לנתוני היום. נסה להריץ מחר עבור היום שהסתיים.")
        else:
            print(f"    [!] אירעה שגיאה בבקשה ל-Polygon.io: {e}")
        return None


def append_candles_to_csv(candles, filepath):
    rows_to_add = []
    for candle in candles:
        dt_object = pd.to_datetime(candle.timestamp, unit='ms')
        new_row = [
            dt_object.strftime('%Y-%m-%d %H:%M:%S'),
            candle.open, candle.high, candle.low, candle.close,
            candle.volume, candle.vwap, candle.transactions,
            candle.otc if hasattr(candle, 'otc') else ''
        ]
        rows_to_add.append(new_row)
    with open(filepath, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(rows_to_add)
    print(f"    [+] נוספו {len(rows_to_add)} רשומות חדשות לקובץ.")


# ----- פונקציות מהסקריפט של החישוב -----
def calculate_and_save_pair(pair_to_calc, base_df1, base_df2, operation):
    print(f"--- מתחיל חישוב עבור: {pair_to_calc} ---")
    CALCULATION_COLUMN = 'close'
    merged_df = pd.merge(base_df1[[CALCULATION_COLUMN]], base_df2[[CALCULATION_COLUMN]],
                         left_index=True, right_index=True,
                         suffixes=('_1', '_2'), how='inner')

    if operation == 'multiply':
        result_series = merged_df[f'{CALCULATION_COLUMN}_1'] * merged_df[f'{CALCULATION_COLUMN}_2']
    elif operation == 'divide':
        result_series = merged_df[f'{CALCULATION_COLUMN}_1'] / merged_df[f'{CALCULATION_COLUMN}_2']
    else:
        return

    result_df = pd.DataFrame(result_series, columns=[CALCULATION_COLUMN])
    output_filename = os.path.join(DATA_DIR, f"{pair_to_calc.replace(':', '')}_1min_data_2y_calculated.csv")
    result_df.to_csv(output_filename)  # This will overwrite the file with the full, updated data
    print(f"  [v] הצלחה! {len(result_df)} רשומות נשמרו/עודכנו בקובץ: {output_filename}\n")


def run_cross_pair_calculations():
    """
    מפעיל את כל החישובים של הצמדים המוצלבים.
    חשוב: הוא טוען את כל הקבצים מחדש כדי להבטיח שהנתונים מלאים ומעודכנים.
    """
    print("\n--- מתחיל עדכון של קבצים מחושבים ---")
    try:
        eurusd_df = pd.read_csv(os.path.join(DATA_DIR, "EURUSD_1min_data_2y.csv"), index_col='datetime',
                                parse_dates=True)
        gbpusd_df = pd.read_csv(os.path.join(DATA_DIR, "GBPUSD_1min_data_2y.csv"), index_col='datetime',
                                parse_dates=True)
        usdils_df = pd.read_csv(os.path.join(DATA_DIR, "USDILS_1min_data_2y.csv"), index_col='datetime',
                                parse_dates=True)

        calculate_and_save_pair('EURGBP', eurusd_df, gbpusd_df, 'divide')
        calculate_and_save_pair('EURILS', eurusd_df, usdils_df, 'multiply')
        calculate_and_save_pair('GBPILS', gbpusd_df, usdils_df, 'multiply')
    except Exception as e:
        print(f"[!] שגיאה במהלך חישוב הצמדים המוצלבים: {e}")


# ----- פונקציה ראשית משולבת -----
def main():
    if "YOUR_POLYGON_API_KEY" in API_KEY:
        print("!!! שגיאה: יש לעדכן את מפתח ה-API !!!")
        return

    client = RESTClient(api_key=API_KEY)
    print("--- מתחיל סקריפט עדכון יומי של נתונים ---")

    yesterday = datetime.now().date() - timedelta(days=1)

    # חלק 1: עדכון קבצי המקור מה-API
    print("\n--- חלק 1: משיכת עדכונים מה-API ---")
    currency_pairs_to_update = ['C:EURUSD', 'C:GBPUSD', 'C:USDILS']
    for pair in currency_pairs_to_update:
        pair_name = pair.replace('C:', '')
        filename = f"{pair_name}_1min_data_2y.csv"
        filepath = os.path.join(DATA_DIR, filename)

        print(f"\n  -> מעבד את {pair_name}...")

        if not os.path.exists(filepath):
            print(f"    [!] אזהרה: קובץ '{filename}' לא נמצא. מדלג.")
            continue

        last_saved_date = get_last_date_in_file(filepath)

        if last_saved_date is None: continue

        date_to_fetch = last_saved_date + timedelta(days=1)

        while date_to_fetch <= yesterday:
            candles = fetch_daily_candles(client, pair, date_to_fetch)
            if candles:
                append_candles_to_csv(candles, filepath)

            time.sleep(13)
            date_to_fetch += timedelta(days=1)

        print(f"    [=] הקובץ של {pair_name} מעודכן עד לתאריך האחרון הזמין.")

    # חלק 2: עדכון הקבצים המחושבים
    run_cross_pair_calculations()

    print("\n--- סקריפט העדכון המשולב סיים בהצלחה! ---")


if __name__ == "__main__":
    main()