import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).with_name("study_app.db")


def conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    with conn() as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS study_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            study_date TEXT NOT NULL,
            subject TEXT NOT NULL,
            minutes INTEGER NOT NULL,
            memo TEXT
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS test_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_date TEXT NOT NULL,
            test_name TEXT NOT NULL,
            subject TEXT NOT NULL,
            score INTEGER NOT NULL,
            max_score INTEGER NOT NULL
        )
        """)
        c.commit()


def read_df(sql, params=()):
    with conn() as c:
        return pd.read_sql_query(sql, c, params=params)


def run(sql, params=()):
    with conn() as c:
        c.execute(sql, params)
        c.commit()


init_db()
st.title("学習記録・成績管理アプリ")

tab1, tab2 = st.tabs(["学習記録", "成績管理"])


with tab1:
    st.subheader("学習記録を追加")

    with st.form("add_study", clear_on_submit=True):
        study_date = st.date_input("日付")
        subject = st.text_input("科目")
        minutes = st.number_input("学習時間（分）", min_value=0, value=60, step=10)
        memo = st.text_input("メモ（任意）")
        ok = st.form_submit_button("追加")

    if ok:
        if subject.strip() == "":
            st.error("科目を入力してください。")
        else:
            run(
                "INSERT INTO study_logs (study_date, subject, minutes, memo) VALUES (?, ?, ?, ?)",
                (study_date.isoformat(), subject.strip(), int(minutes), memo.strip()),
            )
            st.success("追加しました。")

    st.subheader("一覧")
    df = read_df(
        "SELECT id, study_date, subject, minutes, memo FROM study_logs ORDER BY study_date DESC, id DESC"
    )
    df = df.rename(columns={
        "id": "ID",
        "study_date": "日付",
        "subject": "科目",
        "minutes": "学習時間（分）",
        "memo": "メモ"
    })
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("削除")
    del_id = st.number_input("削除するID", min_value=0, value=0, step=1)
    if st.button("削除する", key="del_study"):
        if del_id == 0:
            st.warning("削除したいIDを入力してください。")
        else:
            run("DELETE FROM study_logs WHERE id = ?", (int(del_id),))
            st.success("削除しました。")


with tab2:
    st.subheader("成績を追加")

    with st.form("add_score", clear_on_submit=True):
        test_date = st.date_input("日付", key="test_date")
        test_name = st.text_input("テスト名（例：小テスト1、期末）")
        subject = st.text_input("科目", key="score_subject")
        max_score = st.number_input("満点", min_value=1, value=100, step=1)
        score = st.number_input("得点", min_value=0, value=80, step=1)
        ok2 = st.form_submit_button("追加")

    if ok2:
        if test_name.strip() == "" or subject.strip() == "":
            st.error("テスト名と科目を入力してください。")
        elif score > max_score:
            st.error("得点が満点を超えています。")
        else:
            run(
                "INSERT INTO test_scores (test_date, test_name, subject, score, max_score) VALUES (?, ?, ?, ?, ?)",
                (test_date.isoformat(), test_name.strip(), subject.strip(), int(score), int(max_score)),
            )
            st.success("追加しました。")

    st.subheader("一覧")
    df2 = read_df("""
        SELECT id, test_date, test_name, subject, score, max_score
        FROM test_scores
        ORDER BY test_date DESC, id DESC
    """)
    df2 = df2.rename(columns={
        "id": "ID",
        "test_date": "日付",
        "test_name": "テスト名",
        "subject": "科目",
        "score": "得点",
        "max_score": "満点"
    })
    st.dataframe(df2, use_container_width=True, hide_index=True)

    st.subheader("削除")
    del_id2 = st.number_input("削除するID", min_value=0, value=0, step=1, key="del_score_id")
    if st.button("削除する", key="del_score"):
        if del_id2 == 0:
            st.warning("削除したいIDを入力してください。")
        else:
            run("DELETE FROM test_scores WHERE id = ?", (int(del_id2),))
            st.success("削除しました。")
