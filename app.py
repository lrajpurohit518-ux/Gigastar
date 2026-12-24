import streamlit as st
import yt_dlp

st.set_page_config(page_title="Gigastar", page_icon="🎬")
st.title("Gigastar")
st.caption("YouTube लिंक से शॉर्ट क्लिप बनाने का शुरुआती वेब ऐप")

url = st.text_input("YouTube वीडियो का लिंक डालें")

if st.button("वीडियो की जानकारी देखें"):
    if not url.strip():
        st.warning("कृपया पहले वैध YouTube URL डालें।")
    else:
        try:
            with yt_dlp.YoutubeDL({"quiet": True, "skip_download": True}) as ydl:
                info = ydl.extract_info(url.strip(), download=False)
            st.success(info.get("title", "वीडियो मिल गया"))
            st.write(f"अवधि: {info.get('duration', 0)} सेकंड")
            if info.get("thumbnail"):
                st.image(info["thumbnail"])
        except Exception as e:
            st.error(f"जानकारी नहीं मिल सकी: {e}")
