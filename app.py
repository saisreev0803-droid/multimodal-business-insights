import streamlit as st
from PIL import Image
from src.deplot_model import extract_table_from_chart
from src.data_parser import parse_table_text
from src.analytics import analyze_revenue_trend
st.set_page_config(page_title="Multimodal Business Insights", layout="wide")
st.title("Multimodal Business Insights Assistant")
st.write("Upload a business chart and extract the underlying data using AI")
uploaded_file = st.file_uploader("Upload a chart image", type=["png","jpg","jpeg"])
if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="Uploaded Chart", use_container_width=True)
    if st.button("Extract Table"):
        with st.spinner("Analyzing Chart..."):
            table_text = extract_table_from_chart(image)
        st.subheader("Extracted Table") 
        st.code(table_text)
        try:
            df = parse_table_text(table_text)
            st.subheader("Parsed DataFrame")
            st.dataframe(df, use_container_width=True)
            df, insights = analyze_revenue_trend(df)
            st.subheader("Data with Growth")
            st.dataframe(df, use_container_width=True)
            st.subheader("Business Insights")
            st.write(f"Overall Trend: **{insights['trend']}**")
            st.write(f"Revenue increased from {insights['start_value']:.2f} "f"to {insights['end_value']:.2f}")
            st.write(f"Highest revenue was in {insights['peak_year']} "f"with value {insights['peak_value']:.2f}")
            st.write(f"Lowest revenue was in {insights['lowest_year']} "f"with value {insights['lowest_value']:.2f}")

        except Exception as e:
            st.error("Could not parse the extracted table into a DataFrame.")
            st.write("Error details:", str(e))
