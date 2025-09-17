import pandas as pd
import plotly.graph_objects as go
import os

# --- תצורה ---
DATA_DIR = "forex_data_polygon"


# --------------------

def main():
    print("מתחיל תהליך השוואה בין כל הצמדים...")

    try:
        files = [f for f in os.listdir(DATA_DIR) if f.endswith('.csv')]
        if not files:
            print(f"לא נמצאו קבצי CSV בתיקייה '{DATA_DIR}'.")
            return
    except FileNotFoundError:
        print(f"שגיאה: התיקייה '{DATA_DIR}' לא נמצאה.")
        return

    # יצירת DataFrame שיאחד את כל נתוני הסגירה
    all_closes = pd.DataFrame()

    for filename in files:
        filepath = os.path.join(DATA_DIR, filename)
        pair_name = filename.split('_')[0]

        df = pd.read_csv(filepath, index_col='datetime', parse_dates=True)
        # דוגמים לרמה יומית כדי שההשוואה תהיה ברורה
        daily_close = df['close'].resample('D').last()
        all_closes[pair_name] = daily_close

    # נרמול הנתונים: נציג את השינוי באחוזים מהיום הראשון
    # זה מאפשר להשוות את כולם על אותו סולם (מתחיל מ-100)
    normalized_closes = (all_closes / all_closes.iloc[0] * 100).dropna()

    print("יוצר גרף השוואתי...")
    fig = go.Figure()

    for pair in normalized_closes.columns:
        fig.add_trace(go.Scatter(x=normalized_closes.index,
                                 y=normalized_closes[pair],
                                 mode='lines',
                                 name=pair))

    fig.update_layout(
        title_text='השוואת ביצועים בין צמדי מטבעות (מנורמל)',
        xaxis_title='תאריך',
        yaxis_title='ביצועים מנורמלים (התחלה = 100)',
        legend_title_text='צמדי מטבעות'
    )

    fig.show()
    print("גרף ההשוואה נוצר בהצלחה ונפתח בדפדפן.")


if __name__ == "__main__":
    main()