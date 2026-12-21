"""
Веб-чат до бази знань видавництва «Зоряний лист» з лічильником токенів.

Відповідає Gemini, а вартість рахується так, ніби це була платна Claude Sonnet 5.5.

Запуск (спершу один раз index.py):
    .venv\\Scripts\\streamlit run web_chat.py
"""

import streamlit as st
from chromadb.errors import NotFoundError

from chunks import chunks
from config import EMBED_DIM, EMBED_MODEL, MODEL, THRESHOLD, TOP_K

# ціни Anthropic API за 1 млн токенів, $ (перевірте актуальні: claude.com/pricing)
CLAUDE_NAME, PRICE_IN, PRICE_OUT = "Claude Sonnet 5.5", 2.00, 10.00

SUGGESTIONS = ["Яка знижка для бібліотек?",
               "Скільки коштує подарункове пакування?",
               "За якими критеріями оцінюють рукопис?",
               "Чи можна подати рукопис у кілька видавництв?"]

st.set_page_config(page_title="Видавництво «Зоряний лист»", page_icon=":material/menu_book:")

try:
    from ask import generate
    from search import col, search
except NotFoundError:
    st.error("База ще порожня. Спершу запустіть: `.venv\\Scripts\\python index.py`")
    st.stop()


def cost(tokens_in, tokens_out):
    return (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1_000_000


def num(n):
    return f"{n:,}".replace(",", " ")


def show_answer(m):
    if m["found"]:
        passed = sum(r["similarity"] >= m["threshold"] for r in m["found"])
        with st.expander(f"Знайдено: {passed} з {len(m['found'])} пройшли поріг · {m['label']}",
                         icon=":material/search:", type="compact"):
            for r in m["found"]:
                mark = ":green[✓]" if r["similarity"] >= m["threshold"] else ":red[✗]"
                st.markdown(f"{mark} **{r['id']}** · {r['section']} · sim `{r['similarity']:.3f}` "
                            f"· dist `{r['distance']:.3f}`")
                st.caption(r["text"])
    st.markdown(m["content"])
    if m["in"]:
        st.caption(f":material/toll: запит {num(m['in'])} + відповідь {num(m['out'])} = "
                   f"**{num(m['in'] + m['out'])}** токенів · {CLAUDE_NAME}: "
                   f"**\\${cost(m['in'], m['out']):.5f}**")
    elif m.get("error"):
        st.caption(":material/toll: 0 токенів — помилка запиту, відповіді не було")
    else:
        st.caption(":material/toll: 0 токенів — жоден чанк не пройшов поріг, модель не викликалась")


st.session_state.setdefault("messages", [])
answers = [m for m in st.session_state.messages if m["role"] == "assistant"]

with st.sidebar:
    st.button("Новий діалог", icon=":material/edit_square:", width="stretch",
              help="Очищає діалог і лічильник.",
              on_click=lambda: st.session_state.update(messages=[]))

    st.subheader("Токени в цьому діалозі")
    total_in, total_out = sum(m["in"] for m in answers), sum(m["out"] for m in answers)
    left, right = st.columns(2)
    left.metric("Запити", num(total_in), help=f"\\${PRICE_IN:.2f} за 1 млн токенів")
    right.metric("Відповіді", num(total_out), help=f"\\${PRICE_OUT:.2f} за 1 млн токенів")
    left.metric("Разом", num(total_in + total_out))
    right.metric("Сума", f"${cost(total_in, total_out):.5f}")
    paid = sum(1 for m in answers if m["in"])
    if paid:
        average = cost(total_in, total_out) / paid
        st.caption(f"Звернень до моделі: {paid}. 1000 таких запитів ≈ \\${average * 1000:.2f}")
    st.caption(f"Умовна ціна, якби відповідала {CLAUDE_NAME}. Токени порахував Gemini; "
               "Claude ділить текст на токени інакше, тому сума приблизна.")

    st.subheader("Пошук")
    top_k = st.slider("top-k", 1, 6, TOP_K, help="Більше чанків у промпті — більше токенів запиту.")
    threshold = st.slider("Поріг similarity", 0.40, 0.90, THRESHOLD, step=0.01,
                          help="Чанки нижче порога не потрапляють у промпт.")
    sources = st.multiselect("Фільтр за джерелом", list(dict.fromkeys(c["source"] for c in chunks)),
                             placeholder="усі")
    st.caption(f"Записів у базі: {col.count()} · відповідає {MODEL} · пошук {EMBED_MODEL}, {EMBED_DIM}")

st.title("Видавництво «Зоряний лист»")
st.caption("Відповідаю лише за FAQ, правилами співпраці та правилами прийому рукописів.")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        if m["role"] == "assistant":
            show_answer(m)
        else:
            st.markdown(m["content"])

prompt = st.chat_input("Поставте питання про замовлення, знижки чи рукописи…", submit_mode="disable")

if not st.session_state.messages:
    slot = st.empty()
    prompt = prompt or slot.pills("Спробуйте:", SUGGESTIONS, label_visibility="collapsed")
    if prompt:
        slot.empty()

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    label = f"top-k {top_k}, поріг {threshold:.2f}"
    if sources:
        label += f", фільтр: {', '.join(sources)}"

    found, tokens_in, tokens_out, error = [], 0, 0, False
    with st.chat_message("assistant"), st.spinner("Шукаю відповідь…"):
        try:
            found = search(prompt, top_k, {"source": {"$in": sources}} if sources else None)
            text, tokens_in, tokens_out = generate(prompt, [r for r in found if r["similarity"] >= threshold])
        except Exception as e:   # ключ / ліміт / мережа
            text, error = f"⚠ Помилка Gemini API: {e}", True
    st.session_state.messages.append({"role": "assistant", "content": text, "found": found,
                                      "threshold": threshold, "label": label,
                                      "in": tokens_in, "out": tokens_out, "error": error})
    st.rerun()
