import streamlit as st
import pandas as pd

st.title("CSV Offer Filter App")

# --- 1. Upload file ---
file = st.file_uploader("Upload your CSV file", type=["csv"])

if file:
    df = pd.read_csv(file)
    st.write("File loaded successfully!")

    # --- 2. Data processing ---
    df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce', dayfirst=True)
    df['CONVERSION'] = pd.to_numeric(df['CONVERSION'], errors='coerce')

    today = pd.to_datetime('2026-05-07')
    date_threshold = today - pd.Timedelta(days=10)

    filtered_conversion_data = df[
        (df['CONVERSION'] >= 1) &
        (df['DATE'] <= date_threshold)
    ].copy()

    max_dates = df.groupby(['DATA', 'OFFER'])['DATE'].max().reset_index()
    latest = pd.merge(df, max_dates, on=['DATA', 'OFFER', 'DATE'])

    keep_pairs = latest[latest['CONVERSION'] >= 1][['DATA', 'OFFER']].drop_duplicates()
    keep_pairs = list(keep_pairs.itertuples(index=False, name=None))

    final_filtered = filtered_conversion_data[
        filtered_conversion_data[['DATA', 'OFFER']].apply(tuple, axis=1).isin(keep_pairs)
    ]

    # --- 3. Input offers ---
    offer_input = st.text_input("Enter offer names (comma separated)")

    if offer_input:
        offers = [x.strip() for x in offer_input.split(",")]

        for offer in offers:
            result = final_filtered[final_filtered['OFFER'] == offer]

            st.subheader(f"Results for: {offer}")

            if not result.empty:
                st.dataframe(result)
            else:
                st.write("No data found")

    else:
        st.subheader("All filtered data")
        st.dataframe(final_filtered)
