import hashlib

import streamlit as st


def render_app(get_pdf_text, get_text_chunks, get_vectorstore, answer_question):
    st.set_page_config(
        page_title="Paperwise | PDF assistant",
        page_icon="📚",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
        :root { --ink:#f3f5ff; --muted:#a0abc4; --blue:#a995ff; --line:rgba(173,184,220,.15); }
        html,body,[class*="css"] { font-family:'DM Sans',sans-serif; }
        .stApp, .stApp p, .stApp label, .stApp [data-testid="stMarkdownContainer"] { color:#edf1ff; }
        .stApp { background:radial-gradient(ellipse at 78% -8%,rgba(105,79,255,.24),transparent 35%),radial-gradient(ellipse at 5% 48%,rgba(20,171,190,.10),transparent 30%),linear-gradient(145deg,#090e1b 0%,#0d1424 54%,#101629 100%);color:var(--ink); }
        .block-container { max-width:1240px;padding-top:2.2rem;padding-bottom:3.5rem; }
        [data-testid="stHeader"] { background:rgba(9,14,27,.55); }
        [data-testid="stMainBlockContainer"] { color:#f3f5ff; }
        [data-testid="stSidebar"] { background:linear-gradient(180deg,#111b30 0%,#0a1120 100%);border-right:1px solid rgba(255,255,255,.08); }
        [data-testid="stSidebar"] * { color:#edf2ff; }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] section { background:rgba(255,255,255,.045);border:1px dashed rgba(180,190,230,.25);border-radius:14px; }
        [data-testid="stSidebar"] [data-testid="stFileUploader"] small { color:#aebbd2 !important; }
        [data-testid="stSidebar"] .stButton button { width:100%;border:0;border-radius:11px;padding:.7rem 1rem;color:#fff;font-weight:700;background:linear-gradient(135deg,#a58bff,#645dff);box-shadow:0 8px 24px rgba(105,83,255,.28); }
        [data-testid="stSidebar"] .stButton button:hover { border:0;filter:brightness(1.08); }
        .brand { display:flex;align-items:center;gap:12px;margin:.2rem 0 2.2rem; }
        .brand-icon { width:42px;height:42px;display:grid;place-items:center;border-radius:13px;background:linear-gradient(135deg,#b49cff,#6965ff);font-size:21px;box-shadow:0 8px 28px rgba(115,94,255,.38); }
        .brand-name { font-family:Manrope,sans-serif;font-size:18px;font-weight:800;letter-spacing:-.4px; }
        .brand-sub { font-size:11px;color:#aebbd2;letter-spacing:1.5px;text-transform:uppercase;margin-top:1px; }
        .side-label { font-size:10px;font-weight:800;letter-spacing:1.5px;text-transform:uppercase;color:#97a6c3;margin:1.3rem 0 .65rem; }
        .side-card { padding:13px 14px;border-radius:13px;background:rgba(255,255,255,.045);border:1px solid rgba(178,190,230,.12);margin:10px 0; }
        .side-card-title { font-size:12px;color:#aebbd2;margin-bottom:5px; }
        .side-card-value { font-size:14px;font-weight:600;overflow-wrap:anywhere; }
        .hero { position:relative;overflow:hidden;padding:36px 38px 31px;border-radius:26px;border:1px solid rgba(174,184,230,.16);background:linear-gradient(118deg,rgba(26,37,66,.96),rgba(24,28,61,.92) 55%,rgba(54,37,94,.85));box-shadow:0 24px 80px rgba(0,0,0,.24),inset 0 1px rgba(255,255,255,.06);margin-bottom:27px; }
        .hero:after { content:'✦';position:absolute;right:48px;top:-103px;font-size:310px;line-height:1;color:rgba(190,176,255,.075);text-shadow:0 0 85px rgba(149,111,255,.3);pointer-events:none; }
        .hero > * { position:relative;z-index:1; }
        .eyebrow { display:inline-flex;align-items:center;gap:8px;color:#c4b6ff;font-size:10px;font-weight:800;letter-spacing:1.9px;text-transform:uppercase;margin-bottom:14px; }
        .eyebrow:before { content:'';width:7px;height:7px;border-radius:50%;background:#a996ff;box-shadow:0 0 14px #a996ff; }
        .hero h1 { font-family:Manrope,sans-serif;color:#fff;font-size:46px;line-height:1.12;letter-spacing:-2px;margin:0 0 13px;max-width:650px;text-shadow:0 5px 30px rgba(0,0,0,.17); }
        .hero p { font-size:14px;color:#b8c2d8;margin:0;max-width:560px;line-height:1.7; }
        .feature-strip { display:flex;gap:9px;flex-wrap:wrap;margin-top:19px; }
        .feature-pill { background:rgba(255,255,255,.055);border:1px solid rgba(201,207,238,.16);border-radius:999px;padding:8px 13px;color:#d1d7e8;font-size:11px;font-weight:600;backdrop-filter:blur(8px); }
        .section-title { font-family:Manrope,sans-serif;font-size:19px;font-weight:800;color:#f1f3ff;margin:1.1rem 0 .25rem;letter-spacing:-.35px; }
        .section-caption { color:#98a5bf;font-size:13px;margin-bottom:15px; }
        .empty-state { text-align:center;padding:55px 24px 51px;background:linear-gradient(145deg,rgba(19,29,49,.88),rgba(17,24,42,.88));border:1px solid rgba(174,184,230,.14);border-radius:23px;box-shadow:0 18px 55px rgba(0,0,0,.17),inset 0 1px rgba(255,255,255,.035); }
        .empty-icon { font-size:36px;margin-bottom:12px; }
        .empty-title { font-family:Manrope,sans-serif;font-size:20px;font-weight:800;color:#f3f4ff;margin-bottom:7px; }
        .empty-copy { font-size:13px;color:#9ca9c2;max-width:430px;margin:auto;line-height:1.7; }
        [data-testid="stChatMessage"] { background:linear-gradient(145deg,rgba(24,34,56,.92),rgba(17,25,43,.94));border:1px solid rgba(175,187,226,.13);border-radius:17px;padding:14px 17px;margin-bottom:12px;box-shadow:0 10px 30px rgba(0,0,0,.13);color:#e9edfa; }
        [data-testid="stChatMessage"] p { color:#e9edfa;line-height:1.7; }
        .stChatInput textarea { border-radius:14px !important;background:#111a2d !important;color:#f3f5ff !important;border:1px solid rgba(175,187,226,.2) !important; }
        .stAlert { border-radius:12px; }
        [data-testid="stMetric"] { background:linear-gradient(145deg,rgba(22,33,55,.9),rgba(15,23,40,.92));border:1px solid rgba(175,187,226,.12);padding:15px 18px;border-radius:16px; }
        [data-testid="stMetricLabel"] { color:#9eabc4 !important; }
        [data-testid="stMetricValue"] { color:#f3f4ff !important;font-family:Manrope,sans-serif; }
        .stButton button { border-radius:11px;transition:transform .16s ease,filter .16s ease; }
        .stButton button:hover { transform:translateY(-1px);filter:brightness(1.08); }
        footer { visibility:hidden; }
        @media (max-width:700px) { .hero{padding:28px 23px}.hero h1{font-size:35px}.hero:after{right:-55px;font-size:230px} }
        </style>
        """,
        unsafe_allow_html=True,
    )

    for key, initial in {
        "vectorstore": None,
        "processed_pdf_id": None,
        "pdf_name": None,
        "messages": [],
        "selected_pdf_id": None,
    }.items():
        if key not in st.session_state:
            st.session_state[key] = initial

    with st.sidebar:
        st.markdown(
            '<div class="brand"><div class="brand-icon">📚</div><div><div class="brand-name">Paperwise</div><div class="brand-sub">PDF study assistant</div></div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="side-label">Your document</div>', unsafe_allow_html=True)
        pdf_doc = st.file_uploader("Choose a PDF to get started", type=["pdf"], label_visibility="collapsed")

        if pdf_doc is not None:
            pdf_id = hashlib.sha256(pdf_doc.getvalue()).hexdigest()
            if pdf_id != st.session_state.selected_pdf_id:
                st.session_state.selected_pdf_id = pdf_id
                st.session_state.messages = []
                if pdf_id != st.session_state.processed_pdf_id:
                    st.session_state.vectorstore = None
                    st.session_state.pdf_name = None

            if st.button("✦  Process PDF", use_container_width=True):
                try:
                    with st.spinner("Reading and indexing your PDF..."):
                        raw_text = get_pdf_text(pdf_doc)
                        if not raw_text.strip():
                            st.error("No readable text found. This PDF may contain scanned pages.")
                        else:
                            chunks = get_text_chunks(raw_text)
                            st.session_state.vectorstore = get_vectorstore(chunks)
                            st.session_state.processed_pdf_id = pdf_id
                            st.session_state.pdf_name = pdf_doc.name
                            st.session_state.messages = []
                            st.success(f"Ready to chat · {len(chunks)} sections indexed")
                except Exception as exc:
                    st.error(f"Could not process this PDF: {exc}")

        if st.session_state.vectorstore is not None:
            st.markdown('<div class="side-label">Indexed document</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="side-card"><div class="side-card-title">READY TO SEARCH</div><div class="side-card-value">📄 {st.session_state.pdf_name or "PDF indexed"}</div></div>',
                unsafe_allow_html=True,
            )
            st.caption("Index created locally for this PDF.")
        else:
            st.markdown('<div class="side-label">How it works</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="side-card"><div class="side-card-title">01 · Upload</div><div class="side-card-value">Choose a PDF from your device</div></div><div class="side-card"><div class="side-card-title">02 · Process</div><div class="side-card-value">Build a searchable document index</div></div><div class="side-card"><div class="side-card-title">03 · Ask</div><div class="side-card-value">Get answers grounded in your PDF</div></div>',
                unsafe_allow_html=True,
            )
        st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
        st.caption("Powered by Gemini · Your questions stay in this session")

    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">Your personal reading companion</div>
          <h1>Make every PDF<br>easier to understand.</h1>
          <p>Ask questions in plain language and get clear answers grounded in the document you upload.</p>
          <div class="feature-strip">
            <span class="feature-pill">✦ Answers from your PDF</span>
            <span class="feature-pill">⌕ Find key details quickly</span>
            <span class="feature-pill">▤ Built for long documents</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.vectorstore is not None:
        metric_a, metric_b, metric_c = st.columns(3)
        metric_a.metric("DOCUMENT", "1 PDF")
        metric_b.metric("INDEXED SECTIONS", st.session_state.vectorstore.index.ntotal)
        metric_c.metric("AI MODEL", "Flash Lite")

    st.markdown('<div class="section-title">Ask your document</div>', unsafe_allow_html=True)
    if st.session_state.vectorstore is None:
        st.markdown(
            '<div class="empty-state"><div class="empty-icon">📖</div><div class="empty-title">Your reading space is ready</div><div class="empty-copy">Upload a PDF in the left panel and press <b>Process PDF</b>. Once it is indexed, you can ask questions here.</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="section-caption">Currently exploring <b>{st.session_state.pdf_name or "your PDF"}</b> · Answers are based on its contents</div>',
            unsafe_allow_html=True,
        )
        if not st.session_state.messages:
            with st.chat_message("assistant", avatar="📚"):
                st.markdown("Hi! I’ve read your PDF. What would you like to find out?")

        for message in st.session_state.messages:
            with st.chat_message(message["role"], avatar="📚" if message["role"] == "assistant" else "🧑"):
                st.markdown(message["content"])

        question = st.chat_input("Ask something about your PDF…")
        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user", avatar="🧑"):
                st.markdown(question)
            with st.chat_message("assistant", avatar="📚"):
                with st.spinner("Finding the answer in your PDF…"):
                    try:
                        answer = answer_question(question, st.session_state.vectorstore)
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    except Exception as exc:
                        st.error(f"Could not generate an answer: {exc}")
