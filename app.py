import os
import json
import random
import pandas as pd
import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))

def load_jsonl(path):
    with open(path, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]

@st.cache_data
def load_data():
    docs = load_jsonl(os.path.join(BASE, 'data', 'documents.jsonl'))
    claims = load_jsonl(os.path.join(BASE, 'data', 'claims.jsonl'))
    questions = load_jsonl(os.path.join(BASE, 'data', 'questions.jsonl'))
    try:
        results = load_jsonl(os.path.join(BASE, 'results', 'run_all.jsonl'))
    except FileNotFoundError:
        results = []
    try:
        metrics = pd.read_csv(os.path.join(BASE, 'results', 'metrics_summary.csv'))
    except FileNotFoundError:
        metrics = pd.DataFrame()
    return docs, claims, questions, results, metrics

docs, claims, questions, results, metrics = load_data()
claim_map = {c['claim_id']: c for c in claims}


PADIC_PATH = {
    'C01': [0,0,0], 'C02': [1,1,2], 'C03': [0,0,0], 'C04': [0,0,0],
    'C05': [2,0,0], 'C06': [2,0,0], 'C07': [2,0,0], 'C08': [1,0,0],
    'C09': [1,0,0], 'C10': [0,0,1], 'C11': [1,1,1], 'C12': [1,2,1],
    'C13': [0,0,2], 'C14': [2,0,2], 'C15': [1,1,1], 'C16': [0,0,1],
    'C17': [0,0,2], 'C18': [0,0,1], 'C19': [1,1,2], 'C20': [1,2,2],
    'C21': [0,0,2], 'C22': [1,2,2], 'C23': [1,1,2], 'C24': [1,1,2],
    'C25': [1,1,2], 'C26': [1,0,2], 'C27': [0,0,0], 'C28': [0,0,0],
    'C29': [2,0,0], 'C30': [2,0,0], 'C31': [0,0,0], 'C32': [0,0,1],
    'C33': [1,1,0], 'C34': [2,2,2], 'C35': [1,1,2], 'C36': [2,2,2],
    'C37': [2,0,0], 'C38': [2,0,0], 'C39': [0,0,0], 'C40': [2,0,0],
    'C41': [0,0,1],
}

st.set_page_config(page_title="AI-детектив", layout="wide")
st.title("AI-детектив — исследовательский стенд")
st.caption(f"Данные загружены из: {BASE}")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Вопрос и режим", "Стресс-тесты", "p-adic ветви", "Сравнение режимов"]
)


with tab1:
    q_options = [f"{q['question_id']} — {q['question']}" for q in questions]
    q_sel = st.selectbox("Выберите вопрос", q_options)
    qid = q_sel.split(' — ')[0]
    q = next(x for x in questions if x['question_id'] == qid)

    mode = st.radio("Режим", ["A", "B", "C"], horizontal=True)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Эталон")
        st.write(f"**Статус:** {q['gold_status']}")
        st.write(f"**Ответ:** {q['gold_answer']}")
        st.write(f"**Evidence:** {q['gold_evidence_ids']}")
        st.write(f"**Counterevidence:** {q['gold_counterevidence_ids']}")

    with col2:
        st.subheader("Ответ модели")
        saved = [r for r in results
                 if r['question_id'] == qid and r['mode'] == mode]
        if saved:
            r = saved[0]
            if r['valid']:
                p = r['parsed']
                st.write(f"**Статус:** {p['status']}")
                st.write(f"**Confidence:** {p['confidence']}")
                st.write(f"**Ответ:** {p['answer']}")
                st.write(f"**Explanation:** {p['explanation']}")
                st.write(f"**Evidence:** {p['evidence_ids']}")
                st.write(f"**Counterevidence:** {p['counterevidence_ids']}")
            else:
                st.error("Ответ не прошёл валидацию")
                st.code(r['raw'])
        else:
            st.info("Для этого вопроса и режима сохранённого ответа нет.")


    if saved and saved[0]['valid']:
        p = saved[0]['parsed']
        all_ids = p['evidence_ids'] + p['counterevidence_ids']
        if all_ids:
            st.subheader("Тексты evidence / counterevidence")
            for cid in all_ids:
                if cid in claim_map:
                    label = "evidence" if cid in p['evidence_ids'] else "counterevidence"
                    st.write(f"**{cid}** ({label}): {claim_map[cid]['text']}")


with tab2:
    st.subheader("1. Перестановка документов (random_state=42)")
    if st.button("Показать перемешанный порядок"):
        shuffled = docs.copy()
        random.Random(42).shuffle(shuffled)
        st.write([d['document_id'] for d in shuffled])

    st.subheader("2. Удаление посылки из контекста B")
    cid_del = st.selectbox("Какой claim удалить",
                           [c['claim_id'] for c in claims])
    st.caption(f"Удаляется: {cid_del} — {claim_map[cid_del]['text']}")

    st.subheader("3. Добавление противоречия")
    st.text_area(
        "Текст противоречия",
        value="Свидетель X утверждает, что видел, как Ковалёва скачала сборку 12.03.2026"
    )


with tab3:
    st.subheader("p-adic группировка (p=3)")
    branches = {}
    for cid, path in PADIC_PATH.items():
        branches.setdefault(tuple(path), []).append(cid)
    for path in sorted(branches):
        with st.expander(f"ВЕТВЬ {list(path)} ({len(branches[path])} claims)"):
            for cid in branches[path]:
                st.write(f"{cid}: {claim_map[cid]['text']}")


with tab4:
    st.subheader("Сводка метрик по режимам")
    if not metrics.empty:
        st.dataframe(metrics)
    else:
        st.info("metrics_summary.csv не найден")

    if results:
        df = pd.DataFrame([
            {'question_id': r['question_id'],
             'mode': r['mode'],
             'status': r['parsed']['status'] if r['valid'] else 'INVALID',
             'confidence': r['parsed']['confidence'] if r['valid'] else None}
            for r in results
        ])
        st.subheader("Статусы по вопросам и режимам")
        st.dataframe(df.pivot(index='question_id', columns='mode', values='status'))
        st.subheader("Confidence по вопросам и режимам")
        st.dataframe(df.pivot(index='question_id', columns='mode', values='confidence'))