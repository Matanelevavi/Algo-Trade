import pandas as pd
import os

# --- תצורה ---
# שם התיקייה שבה שמורים קבצי המקור ויישמרו הקבצים החדשים
DATA_DIR = "forex_data_polygon"

# עמודה בסיסית לביצוע החישובים (בדרך כלל 'close' היא המתאימה ביותר)
CALCULATION_COLUMN = 'close'


# --------------------

def calculate_and_save_pair(pair_to_calc, base_df1, base_df2, operation):
    """
    פונקציה כללית שמקבלת שני DataFrames ופעולה חשבונית,
    מחשבת את הצמד החדש ושומרת אותו לקובץ.
    """
    print(f"--- מתחיל חישוב עבור: {pair_to_calc} ---")

    # מיזוג שתי הטבלאות על בסיס התאריך המשותף
    # 'inner' join מבטיח שניקח רק חותמות זמן שקיימות בשני הקבצים
    merged_df = pd.merge(base_df1[[CALCULATION_COLUMN]], base_df2[[CALCULATION_COLUMN]],
                         left_index=True, right_index=True,
                         suffixes=('_1', '_2'), how='inner')

    # ביצוע הפעולה החשבונית
    if operation == 'multiply':
        result_series = merged_df[f'{CALCULATION_COLUMN}_1'] * merged_df[f'{CALCULATION_COLUMN}_2']
    elif operation == 'divide':
        result_series = merged_df[f'{CALCULATION_COLUMN}_1'] / merged_df[f'{CALCULATION_COLUMN}_2']
    else:
        print(f"[!] פעולה לא ידועה: {operation}")
        return

    # יצירת DataFrame חדש עבור התוצאה
    result_df = pd.DataFrame(result_series, columns=[CALCULATION_COLUMN])

    # שמירת הקובץ החדש
    output_filename = os.path.join(DATA_DIR, f"{pair_to_calc.replace(':', '')}_1min_data_2y_calculated.csv")
    result_df.to_csv(output_filename)

    print(f"  [v] הצלחה! {len(result_df)} רשומות נשמרו בקובץ: {output_filename}\n")


def main():
    """
    הפונקציה הראשית שטוענת את קבצי המקור ומפעילה את החישובים.
    """
    print("מתחיל תהליך חישוב צמדים מוצלבים...")

    # הגדרת נתיבי הקבצים הנדרשים
    eurusd_file = os.path.join(DATA_DIR, "EURUSD_1min_data_2y.csv")
    gbpusd_file = os.path.join(DATA_DIR, "GBPUSD_1min_data_2y.csv")
    usdils_file = os.path.join(DATA_DIR, "USDILS_1min_data_2y.csv")

    required_files = {
        'EURUSD': eurusd_file,
        'GBPUSD': gbpusd_file,
        'USDILS': usdils_file
    }

    # בדיקה שכל קבצי המקור קיימים
    for name, path in required_files.items():
        if not os.path.exists(path):
            print(f"!!! שגיאה: קובץ המקור '{path}' לא נמצא. לא ניתן להמשיך.")
            return

    # טעינת קבצי המקור ל-DataFrames
    print("טוען קבצי מקור...")
    try:
        eurusd_df = pd.read_csv(eurusd_file, index_col='datetime', parse_dates=True)
        gbpusd_df = pd.read_csv(gbpusd_file, index_col='datetime', parse_dates=True)
        usdils_df = pd.read_csv(usdils_file, index_col='datetime', parse_dates=True)
        print("קבצי המקור נטענו בהצלחה.\n")
    except Exception as e:
        print(f"!!! שגיאה בטעינת הקבצים: {e}")
        return

    # 1. חישוב EURGBP = EURUSD / GBPUSD
    calculate_and_save_pair('EURGBP', eurusd_df, gbpusd_df, 'divide')

    # 2. חישוב EURILS = EURUSD * USDILS
    calculate_and_save_pair('EURILS', eurusd_df, usdils_df, 'multiply')

    # 3. חישוב GBPILS = GBPUSD * USDILS
    calculate_and_save_pair('GBPILS', gbpusd_df, usdils_df, 'multiply')

    print("--- כל החישובים הסתיימו בהצלחה! ---")


if __name__ == "__main__":
    main()