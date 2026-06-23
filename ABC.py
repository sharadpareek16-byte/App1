import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Excel Forecast Checker", layout="wide")

st.title("📊 Excel Column Analyzer — Forecasting Readiness Check")
st.write(
    "Upload any Excel file. For every **numerical** column, this app will:\n"
    "1. Plot a histogram\n"
    "2. Calculate the Mean and Median\n"
    "3. Check if Mean ≈ Median → if close, it suggests the data may be suitable for forecasting"
)

# Threshold slider lets the user define how "close" mean and median must be
threshold = st.slider(
    "Closeness threshold (% difference between Mean and Median)",
    min_value=1, max_value=50, value=10,
    help="If the % difference between mean and median is below this value, "
         "the column is flagged as suitable for forecasting."
)

uploaded_file = st.file_uploader("Upload your Excel file", type=["xlsx", "xls"])

if uploaded_file is not None:
    try:
        # If the workbook has multiple sheets, let the user pick one
        xls = pd.ExcelFile(uploaded_file)
        sheet_name = st.selectbox("Select sheet", xls.sheet_names)
        df = pd.read_excel(xls, sheet_name=sheet_name)

        st.subheader("Preview of Data")
        st.dataframe(df.head())

        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        if not numeric_cols:
            st.warning("No numerical columns found in this sheet.")
        else:
            st.subheader("Column-wise Analysis")

            summary_rows = []

            for col in numeric_cols:
                col_data = df[col].dropna()

                if col_data.empty:
                    continue

                mean_val = col_data.mean()
                median_val = col_data.median()

                # % difference relative to the mean (avoid divide-by-zero)
                if mean_val != 0:
                    pct_diff = abs(mean_val - median_val) / abs(mean_val) * 100
                else:
                    pct_diff = 0 if median_val == 0 else float("inf")

                is_close = pct_diff <= threshold
                verdict = "✅ The data can be used for forecasting" if is_close \
                    else "❌ The data may NOT be suitable for forecasting"

                summary_rows.append({
                    "Column": col,
                    "Mean": round(mean_val, 3),
                    "Median": round(median_val, 3),
                    "% Difference": round(pct_diff, 2),
                    "Verdict": verdict
                })

                with st.expander(f"Column: {col}"):
                    c1, c2 = st.columns([1, 1])

                    with c1:
                        st.write(f"**Mean:** {round(mean_val, 3)}")
                        st.write(f"**Median:** {round(median_val, 3)}")
                        st.write(f"**% Difference:** {round(pct_diff, 2)}%")
                        if is_close:
                            st.success(verdict)
                        else:
                            st.error(verdict)

                    with c2:
                        fig, ax = plt.subplots()
                        ax.hist(col_data, bins=20, color="skyblue", edgecolor="black")
                        ax.set_title(f"Histogram of {col}")
                        ax.set_xlabel(col)
                        ax.set_ylabel("Frequency")
                        st.pyplot(fig)

            st.subheader("Summary Table")
            summary_df = pd.DataFrame(summary_rows)
            st.dataframe(summary_df, use_container_width=True)

            csv = summary_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Summary as CSV",
                data=csv,
                file_name="forecast_summary.csv",
                mime="text/csv"
            )

    except Exception as e:
        st.error(f"Error reading file: {e}")

else:
    st.info("Please upload an Excel file (.xlsx or .xls) to begin.")
