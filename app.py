import streamlit as st
from PIL import Image

from src.deplot_model import extract_table_from_chart
from src.data_parser import parse_table_text
from src.analytics import analyze_revenue_trend
from src.analytics import detect_anomalies


st.set_page_config(page_title="Multimodal Business Insights", layout="wide")

st.title("📊 Multimodal Business Insights Assistant")
st.write("Upload a business chart → extract data using AI → analyze trends and business insights.")

uploaded_file = st.file_uploader(
    "Upload a chart image (png/jpg/jpeg)",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file is not None:
    img = Image.open(uploaded_file).convert("RGB")
    st.image(img, caption="Uploaded Chart", use_container_width=True)

    if st.button("Extract Table"):
        with st.spinner("Analyzing chart..."):
            table_text = extract_table_from_chart(img)

        st.subheader("Extracted Table (raw text)")
        st.code(table_text)

        try:
            df = parse_table_text(table_text)

            st.subheader("Parsed DataFrame")
            st.dataframe(df, use_container_width=True)

            df_with_growth, insights = analyze_revenue_trend(df)
            df_with_anomalies = detect_anomalies(df_with_growth, value_col=insights['value_col'],z_thresh=2.0)
            if insights.get("time_corrected"):
                st.info("ℹ️ Time axis was automatically corrected from inferred consecutive years to months (Jan–Dec).")

            st.subheader("Data with Growth")
            st.dataframe(df_with_growth, use_container_width=True)

            st.subheader("Data with Anomalies")
            st.dataframe(df_with_anomalies, use_container_width=True) 
            st.subheader("Anomaly Detection (Spikes & Drops)")

            anomalies_only = df_with_anomalies[df_with_anomalies["Anomaly"] == True]

            if len(anomalies_only) == 0:
                 st.success("No major spikes or drops detected.")
            else:
                 st.warning(f"Detected {len(anomalies_only)} unusual change(s).")
                 show_cols = [insights["time_col"], insights["value_col"], "Growth_%", "Anomaly_Type"]
                 st.dataframe(anomalies_only[show_cols], use_container_width=True)
  

            st.subheader("Business Insights")
            st.write(f"Overall Trend: **{insights['trend']}**")

            st.write(
                f"{insights['value_col']} changed from **{insights['start_value']:.2f}** "
                f"to **{insights['end_value']:.2f}**."
            )

            st.write(
                f"Peak period: **{insights['peak_period']}** "
                f"with value **{insights['peak_value']:.2f}**."
            )

            st.write(
                f"Lowest period: **{insights['lowest_period']}** "
                f"with value **{insights['lowest_value']:.2f}**."
            )

        except Exception as e:
            st.error("Could not parse/analyze the extracted table.")
            st.write("Error details:", str(e))
