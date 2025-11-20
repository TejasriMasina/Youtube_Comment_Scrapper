import streamlit as st
from youtube_comment_downloader import YoutubeCommentDownloader
import pandas as pd
from io import BytesIO
import time

st.set_page_config(page_title="YouTube Comment Downloader", layout="centered")
st.title("📥 YouTube Comment Downloader")
st.caption("Paste video URL → Download comments as Excel. Works on mobile & desktop.")

# Input fields
video_url = st.text_input("YouTube video URL", placeholder="https://www.youtube.com/watch?v=...")
output_filename = st.text_input("Output filename (will be .xlsx)", value="youtube_comments.xlsx")

start_btn = st.button("⬇️ Download Comments")
clear_btn = st.button("🗑️ Clear Results")

# Session state
if "df" not in st.session_state:
    st.session_state.df = None

# Clear results
if clear_btn:
    st.session_state.df = None
    st.success("Cleared.")

def to_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="comments")
    return buf.getvalue()

def fetch_comments(url: str):
    downloader = YoutubeCommentDownloader()
    for c in downloader.get_comments_from_url(url):
        yield c
        time.sleep(0.1)   # small delay to avoid blocking

# Download comments
if start_btn:
    if not video_url.strip():
        st.warning("Please paste a valid YouTube URL.")
    else:
        comments = []
        progress = st.progress(0)
        status = st.empty()

        try:
            for i, c in enumerate(fetch_comments(video_url.strip())):
                comments.append({
                    "Author": c.get("author"),
                    "Comment": c.get("text"),
                    "Time": c.get("time"),
                    "Likes": c.get("votes") or 0
                })
                status.write(f"Fetched: {i+1} comments")
                progress.progress((i % 100) / 100)

        except Exception as e:
            st.error(f"Error: {e}")

        if comments:
            df = pd.DataFrame(comments)
            st.session_state.df = df
            st.success(f"Done! Total comments: {len(df)}")
            st.dataframe(df.head(100))
        else:
            st.warning("No comments found.")

# Download button
if st.session_state.df is not None:
    df = st.session_state.df
    excel_bytes = to_excel_bytes(df)
    filename = output_filename if output_filename.lower().endswith(".xlsx") else output_filename + ".xlsx"

    st.download_button(
        label="📂 Download Excel",
        data=excel_bytes,
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
