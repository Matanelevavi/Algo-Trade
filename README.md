
# 📈 Algo-Trade: Forex Data Analysis Toolkit

A comprehensive Python toolkit designed to fetch, process, analyze, and visualize Forex market data. This project leverages the **Polygon.io API** for historical minute-by-minute data and relies on powerful libraries like **Pandas** for analysis and **Plotly** for creating professional, interactive visualizations.

This repository is ideal for anyone looking to get started with algorithmic trading, backtest strategies, or simply analyze the behavior of the Forex market.

---

## ✨ Key Features

-   **📈 Fetch Historical Data:** Downloads the last 2 years of minute-by-minute historical data for specified currency pairs.
-   **🧮 Calculate Cross-Pairs:** Automatically computes exchange rates for pairs not fetched directly (e.g., `EUR/GBP`, `EUR/ILS`).
-   **🔄 Daily Data Updates:** Keeps your dataset current by running a script that appends the previous day's data and recalculates all pairs.
-   **📊 Advanced Interactive Visualizations:**
    -   Creates detailed **dashboards** for individual currency pairs, including candlestick charts.
    -   Generates **comparison charts** to analyze the normalized performance of all currency pairs together.
-   **✅ Data Integrity Testing:** Includes a dedicated test script to verify the quality, continuity, and correctness of the collected data.

---

## 🚀 Getting Started

Follow these steps to get the project running on your local machine.

### Prerequisites

-   Python 3.8 or higher
-   Git installed on your system

### 1. Clone the Repository

Open your terminal and clone this repository:
```bash
git clone https://github.com/Matanelevavi/Algo-Trade.git
cd Algo-Trade
```

### 2. Create and Activate a Virtual Environment

It is a best practice to work inside a virtual environment to isolate project dependencies.
```bash
# For Windows
python -m venv venv
venv\Scripts\activate

# For macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

This project includes a `requirements.txt` file to install all necessary libraries with a single command.
```bash
pip install -r requirements.txt
```

### 4. Configure Your API Key (⭐ Crucial Step)

To fetch data from Polygon.io, you need a personal API key.

1.  **Get your free API key:**
    -   Go to [Polygon.io/pricing](https://polygon.io/pricing).
    -   Sign up for the **Free** plan.
    -   Once registered, navigate to your Dashboard and copy your `API Key`.

2.  **Create the configuration file:**
    -   In the project folder, find the file named `config_example.py`.
    -   **Rename this file to `config.py`**.
    -   Open `config.py` with any text editor and paste your API key inside the quotes.

    Your `config.py` file should look like this:
    ```python
    # This is your secret configuration file. It is ignored by Git.
    API_KEY = "YOUR_POLYGON_API_KEY_GOES_HERE"
    ```

---

## ▶️ Usage Guide

Run the scripts in the following order from your terminal (ensure your virtual environment is activated).

### Step 1: Fetch Historical Data

This is the first step and you only need to run it once. It will download 2 years of historical data and create the initial `.csv` files.
```bash
python ForexDataFetcher.py
```

### Step 2: Calculate Cross-Pairs

After fetching the base data, run this script to calculate and save the additional currency pairs.
```bash
python calculate_cross_pairs.py
```

### Step 3: Update Data Daily

Run this script once a day. It will fetch the previous day's data, append it to the source files, and then automatically recalculate the cross-pair files.
```bash
python update_realtime_data.py
```

### Step 4: Visualize the Data

-   **To view a detailed dashboard for a single currency pair:**
    ```bash
    python create_visualization.py
    ```
    The script will prompt you to choose which file you want to display from the data folder.

-   **To compare the performance of all pairs on a single chart:**
    ```bash
    python compare_all_pairs.py
    ```

---

## 🧪 Running the Tests

To ensure your data is clean, up-to-date, and has no unexpected gaps (other than weekends/holidays), you can run the built-in test script.
```bash
python test_data_integrity.py
```

---

## 📂 Project Structure

```
├── forex_data_polygon/       # Directory where all CSV data files are stored (ignored by Git)
├── .gitignore                # Specifies files and folders for Git to ignore
├── config.py                 # Your private config file with the API key (ignored by Git)
├── config_example.py         # An example config file for users to copy
├── requirements.txt          # A list of all required Python packages
├── ForexDataFetcher.py       # Script to perform the initial historical data download
├── calculate_cross_pairs.py  # Script to calculate and save cross-pair data
├── update_realtime_data.py   # Script to update all data files daily
├── test_data_integrity.py    # Script to test the integrity and quality of the data
├── create_visualization.py   # Script to generate a dashboard for a single pair
├── compare_all_pairs.py      # Script to generate a comparison chart for all pairs
└── README.md                 # This file
```

---

## 📜 License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---