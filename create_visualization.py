import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# --- תצורה ---
DATA_DIR = "forex_data_polygon"


# --------------------

def choose_file_to_display():
    """
    מציג למשתמש את הקבצים הזמינים ומבקש ממנו לבחור אחד.
    """
    print("קבצי נתונים זמינים:")
    try:
        files = [f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]
        if not files:
            print(f"לא נמצאו קבצי CSV בתיקייה '{DATA_DIR}'.")
            return None, None

        for i, filename in enumerate(files):
            print(f"  {i + 1}: {filename}")

        while True:
            try:
                choice = int(input("\nאנא בחר את מספר הקובץ להצגה (או 0 ליציאה): "))
                if choice == 0:
                    return None, None
                if 1 <= choice <= len(files):
                    chosen_file = files[choice - 1]
                    # מנסה לחלץ שם יפה לגרף
                    pair_name = chosen_file.split('_')[0]
                    return chosen_file, pair_name
                else:
                    print("בחירה לא חוקית, נסה שוב.")
            except ValueError:
                print("קלט לא חוקי, אנא הזן מספר.")

    except FileNotFoundError:
        print(f"שגיאה: התיקייה '{DATA_DIR}' לא נמצאה.")
        return None, None


def create_dashboard(filename, pair_name):
    """
    יוצר את הדשבורד הפיננסי עבור הקובץ הנבחר.
    """
    filepath = os.path.join(DATA_DIR, filename)
    print(f"\nטוען נתונים מהקובץ: {filepath}...")
    df = pd.read_csv(filepath, index_col='datetime', parse_dates=True)

    # נבדוק אם זה קובץ מחושב (עם עמודה אחת) או קובץ מקור
    if 'open' in df.columns:
        print("דוגם מחדש את הנתונים לרמה יומית...")
        df_daily = df.resample('D').agg({
            'open': 'first', 'high': 'max', 'low': 'min', 'close': 'last', 'volume': 'sum'
        }).dropna()
        is_source_file = True
    else:  # זה קובץ מחושב
        df_daily = df.resample('D').agg({'close': 'last'}).dropna()
        is_source_file = False

    # יצירת מבנה הגרף
    rows = 2 if is_source_file else 1
    row_width = [0.3, 0.7] if is_source_file else [1.0]
    subplot_titles = (f'מחיר {pair_name}', 'נפח מסחר') if is_source_file else (f'מחיר {pair_name}',)

    fig = make_subplots(rows=rows, cols=1, shared_xaxes=True,
                        vertical_spacing=0.03, subplot_titles=subplot_titles,
                        row_width=row_width)

    # הוספת גרף הנרות (אם זה קובץ מקור) או גרף קווי (אם מחושב)
    if is_source_file:
        fig.add_trace(go.Candlestick(x=df_daily.index,
                                     open=df_daily['open'], high=df_daily['high'],
                                     low=df_daily['low'], close=df_daily['close'],
                                     name="נרות יומיים"),
                      row=1, col=1)
        fig.add_trace(go.Bar(x=df_daily.index, y=df_daily['volume'], name='נפח מסחר'),
                      row=2, col=1)
    else:
        fig.add_trace(go.Scatter(x=df_daily.index, y=df_daily['close'], mode='lines', name=f'שער סגירה {pair_name}'),
                      row=1, col=1)

    # עיצוב כללי
    fig.update_layout(
        title_text=f'ניתוח טכני עבור {pair_name}',
        xaxis_title='תאריך', yaxis_title='שער',
        xaxis_rangeslider_visible=False, legend_title_text='מקרא'
    )
    fig.update_xaxes(
        rangeselector=dict(
            buttons=list([
                dict(count=1, label="חודש 1", step="month", stepmode="backward"),
                dict(count=6, label="6 חודשים", step="month", stepmode="backward"),
                dict(count=1, label="שנה 1", step="year", stepmode="backward"),
                dict(step="all", label="הכל")
            ])
        )
    )

    fig.show()
    print("הדשבורד נוצר בהצלחה ונפתח בדפדפן.")


if __name__ == "__main__":
    selected_file, pair_name = choose_file_to_display()
    if selected_file:
        create_dashboard(selected_file, pair_name)
    else:
        print("לא נבחר קובץ. יוצא מהתוכנית.")