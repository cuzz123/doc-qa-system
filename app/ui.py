import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="文档知识库问答", layout="wide")
st.title("文档知识库问答系统")

# 侧边栏：文件上传
with st.sidebar:
    st.header("上传文档")
    uploaded_file = st.file_uploader("选择文件", type=["txt", "md"])
    if uploaded_file and st.button("上传并索引"):
        # 上传
        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
        r = requests.post(f"{API_URL}/upload", files=files)
        if r.ok:
            doc_id = r.json()["id"]
            st.success(f"上传成功：{uploaded_file.name}")
            # 处理（分块+向量化）
            r2 = requests.post(f"{API_URL}/process/{doc_id}")
            if r2.ok:
                st.success(f"索引完成：{r2.json()['chunks']} 个片段")
            else:
                st.error(f"索引失败：{r2.text}")
        else:
            st.error(f"上传失败：{r.text}")

    st.divider()

    # 文档列表
    st.header("已索引的文档")
    r = requests.get(f"{API_URL}/documents")
    if r.ok:
        docs = r.json()
        for d in docs:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.text(d["filename"])
            with col2:
                if d["status"] == "indexed":
                    st.text("√")
                else:
                    st.text("loading...")

# 主区域：对话
st.header("基于文档回答")
doc_id = st.text_input("文档 ID", placeholder="粘贴文档 ID")

if doc_id:
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("输入你的问题"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

        with st.chat_message("assistant"):
            r = requests.post(f"{API_URL}/chat", json={
                "document_id": doc_id,
                "question": prompt,
            })
            if r.ok:
                answer = r.json()["answer"]
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            else:
                st.error(f"查询失败：{r.text}")