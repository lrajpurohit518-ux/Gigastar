import os
import subprocess
import tempfile
import streamlit as st
import yt_dlp

st.set_page_config(page_title="Gigastar", page_icon="🎬")
st.title("Gigastar")
st.caption("Northstar Studio — YouTube लिंक से शॉर्ट MP4 क्लिप बनाएं")

url = st.text_input("YouTube वीडियो का लिंक डालें")

col1, col2 = st.columns(2)
with col1:
    start_sec = st.number_input("शुरुआत (सेकंड)", min_value=0, value=0, step=1)
with col2:
    duration_sec = st.number_input("लंबाई (सेकंड)", min_value=5, max_value=180, value=30, step=5)

if st.button("वीडियो की जानकारी देखें"):
    if not url.strip():
        st.warning("कृपया पहले वैध YouTube URL डालें।")
    else:
        try:
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as ydl:
                info = ydl.extract_info(url.strip(), download=False)
            st.success(info.get("title", "वीडियो मिल गया"))
            st.write(f"अवधि: {info.get('duration', 0)} सेकंड")
            if info.get("thumbnail"):
                st.image(info["thumbnail"])
        except Exception as e:
            st.error(f"जानकारी नहीं मिल सकी: {e}")

if st.button("क्लिप बनाएं"):
    if not url.strip():
        st.warning("कृपया पहले वैध YouTube URL डालें।")
    else:
        try:
            with st.spinner("वीडियो डाउनलोड और कट हो रहा है..."):
                with tempfile.TemporaryDirectory() as tmpdir:
                    raw_path = os.path.join(tmpdir, "source.mp4")
                    out_path = os.path.join(tmpdir, "gigastar_clip.mp4")

                    ydl_opts = {
                        "quiet": True,
                        "no_warnings": True,
                        "format": "bv*+ba/b",
                        "outtmpl": raw_path,
                        "merge_output_format": "mp4",
                        "extractor_args": {
                            "youtube": {
                                "player_client": ["tv_embedded", "ios", "android", "web"],
                            }
                        },
                        "http_headers": {
                            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
                        },
                    }
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.download([url.strip()])

                    cmd = [
                        "ffmpeg",
                        "-y",
                        "-ss",
                        str(int(start_sec)),
                        "-i",
                        raw_path,
                        "-t",
                        str(int(duration_sec)),
                        "-c:v",
                        "libx264",
                        "-c:a",
                        "aac",
                        out_path,
                    ]
                    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

                    with open(out_path, "rb") as f:
                        clip_bytes = f.read()

            st.success("क्लिप तैयार है!")
            st.download_button(
                label="MP4 क्लिप डाउनलोड करें",
                data=clip_bytes,
                file_name="gigastar_clip.mp4",
                mime="video/mp4",
            )
        except Exception as e:
            st.error(f"क्लिप बनाने में दिक्कत आई: {e}")
