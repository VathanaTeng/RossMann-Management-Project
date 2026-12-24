#!/usr/bin/env bash
# 1つのRenderサービスの中で、バックエンドと画面の両方を動かす
# バックエンドは内部（127.0.0.1:8000）だけで待ち受ける。外に出るのはStreamlitだけ。 
(cd backend && python -m uvicorn main:app --host 127.0.0.1 --port 8000) &

cd streamlit_app
python -m streamlit run app.py --server.port "$PORT" --server.address 0.0.0.0 --server.headless true
