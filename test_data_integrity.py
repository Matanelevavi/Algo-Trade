import pandas as pd
import os
from datetime import datetime, timedelta

# --- תצורה ---
DATA_DIR = "forex_data_polygon"
MINIMUM_ROWS = 10000
MAX_GAP_DAYS = 3


# --------------------

def run_test(test_name, success, message=""):
    """ פונקציית עזר להדפסת תוצאות הבדיקה """
    if success:
        print(f"[PASS] {test_name}")
    else:
        print(f"[FAIL] {test_name}: {message}")
    return success


def test_file_existence():
    print("\n--- בדיקה 1: קיום קבצים ---")
    files_to_check = [
        "EURUSD_1min_data_2y.csv", "GBPUSD_1min_data_2y.csv", "USDILS_1min_data_2y.csv",
        "EURGBP_1min_data_2y_calculated.csv", "EURILS_1min_data_2y_calculated.csv", "GBPILS_1min_data_2y_calculated.csv"
    ]
    all_files_exist = True
    for filename in files_to_check:
        path = os.path.join(DATA_DIR, filename)
        if not run_test(f"קובץ '{filename}' קיים", os.path.exists(path), "הקובץ לא נמצא."):
            all_files_exist = False
    return all_files_exist


def test_file_content():
    print("\n--- בדיקה 2: תקינות ותוכן הקבצים ---")
    source_files = ["EURUSD_1min_data_2y.csv", "GBPUSD_1min_data_2y.csv", "USDILS_1min_data_2y.csv"]
    overall_success = True

    for filename in source_files:
        print(f"\n  -> בודק את הקובץ: {filename}")
        path = os.path.join(DATA_DIR, filename)
        try:
            df = pd.read_csv(path, index_col='datetime', parse_dates=True)

            # בדיקת נפח
            if not run_test("נפח נתונים", len(df) > MINIMUM_ROWS, f"בקובץ יש רק {len(df)} שורות."):
                overall_success = False

            # בדיקת עדכניות
            last_date = df.index.max()
            days_diff = (datetime.now() - last_date).days
            if not run_test("עדכניות נתונים", days_diff <= MAX_GAP_DAYS,
                            f"הנתון האחרון הוא מ-{last_date.date()}, לפני {days_diff} ימים."):
                overall_success = False

            # --- בדיקת רציפות משופרת וסופית ---
            timestamps = df.index.to_series()
            gaps = timestamps.diff().dropna()
            max_gap = gaps.max()

            gap_start_time = gaps.idxmax() - max_gap
            day_of_week = gap_start_time.dayofweek # 0=Mon, 3=Thu, 4=Fri

            # --- התיקון כאן ---
            # פער לגיטימי יכול להתחיל ביום חמישי (לפני חג בשישי) או בשישי
            is_weekend_or_holiday_gap = max_gap > timedelta(days=1) and day_of_week in [3, 4]

            test_passed = max_gap < timedelta(days=MAX_GAP_DAYS) or is_weekend_or_holiday_gap

            if not run_test("רציפות נתונים", test_passed, f"נמצא פער נתונים גדול ולא מוסבר של {max_gap}."):
                overall_success = False

        except Exception as e:
            run_test(f"טעינת הקובץ {filename}", False, str(e))
            overall_success = False

    return overall_success

def test_calculations():
    print("\n--- בדיקה 3: נכונות החישובים ---")
    try:
        eurusd_df = pd.read_csv(os.path.join(DATA_DIR, "EURUSD_1min_data_2y.csv"), index_col='datetime',
                                parse_dates=True)
        gbpusd_df = pd.read_csv(os.path.join(DATA_DIR, "GBPUSD_1min_data_2y.csv"), index_col='datetime',
                                parse_dates=True)
        usdils_df = pd.read_csv(os.path.join(DATA_DIR, "USDILS_1min_data_2y.csv"), index_col='datetime',
                                parse_dates=True)

        eurgbp_calc_df = pd.read_csv(os.path.join(DATA_DIR, "EURGBP_1min_data_2y_calculated.csv"), index_col='datetime',
                                     parse_dates=True)
        eurils_calc_df = pd.read_csv(os.path.join(DATA_DIR, "EURILS_1min_data_2y_calculated.csv"), index_col='datetime',
                                     parse_dates=True)
        gbpils_calc_df = pd.read_csv(os.path.join(DATA_DIR, "GBPILS_1min_data_2y_calculated.csv"), index_col='datetime',
                                     parse_dates=True)

        check_random_calculation(eurgbp_calc_df, eurusd_df, gbpusd_df, 'divide', "EURGBP")
        check_random_calculation(eurils_calc_df, eurusd_df, usdils_df, 'multiply', "EURILS")
        check_random_calculation(gbpils_calc_df, gbpusd_df, usdils_df, 'multiply', "GBPILS")

    except Exception as e:
        print(f"[FAIL] נכשל בטעינת קבצים לביצוע בדיקת החישובים: {e}")


def check_random_calculation(calculated_df, df1, df2, op, name):
    common_index = calculated_df.index.intersection(df1.index).intersection(df2.index)
    if common_index.empty:
        run_test(f"חישוב מדגמי עבור {name}", False, "לא נמצאו חותמות זמן משותפות לבדיקה.")
        return

    random_ts = common_index.to_series().sample(1).iloc[0]

    val1 = df1.loc[random_ts]['close']
    val2 = df2.loc[random_ts]['close']

    if op == 'divide':
        expected = val1 / val2
    else:
        expected = val1 * val2

    actual = calculated_df.loc[random_ts]['close']

    success = abs(expected - actual) < 0.00001
    msg = f"בזמן {random_ts}, חישוב: {expected:.5f}, בפועל: {actual:.5f}"
    run_test(f"חישוב מדגמי עבור {name}", success, msg)


def main():
    print("--- מתחיל סקריפט בדיקת תקינות נתונים ---")
    if not os.path.exists(DATA_DIR):
        print(f"[FAIL] תיקיית הנתונים '{DATA_DIR}' לא נמצאה.")
        return

    if test_file_existence():
        test_file_content()
        test_calculations()

    print("\n--- סקריפט הבדיקה סיים את ריצתו. ---")


if __name__ == "__main__":
    main()