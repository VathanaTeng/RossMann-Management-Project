import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"
st.title("チャットで質問")
st.caption("売上予測・店舗情報・精度について聞けます（閲覧専用）。数字はモデルとデータベースから取得します。")

st.session_state.setdefault("msgs", [])
if st.sidebar.button("会話をリセット"):
    st.session_state["msgs"] = []
    st.rerun()

for m in st.session_state["msgs"]:
    st.chat_message(m["role"]).write(m["content"])

if q := st.chat_input("例：店舗453の来週の売上は？"):
    st.session_state["msgs"].append({"role": "user", "content": q})
    st.chat_message("user").write(q)
    with st.chat_message("assistant"):
        with st.spinner("考え中..."):
            try:
                r = requests.post(API + "/chat", json={"messages": st.session_state["msgs"]}, timeout=90)
                reply = r.json()["reply"] if r.ok else "エラーが発生しました。バックエンドの画面を確認してください。"
            except requests.ConnectionError:
                reply = "バックエンドに接続できません。backend フォルダで uvicorn を起動してください。"
        st.write(reply)
    st.session_state["msgs"].append({"role": "assistant", "content": reply})
