"""Load and chunk knowledge_base files with explicit rglob (avoids glob edge cases)."""

from __future__ import annotations

import logging
from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings

logger = logging.getLogger(__name__)


def _load_documents(base: Path) -> list[Document]:
    if not base.exists():
        base.mkdir(parents=True, exist_ok=True)
        placeholder = base / "README.md"
        if not placeholder.exists():
            placeholder.write_text(
                "# 知識庫\n\n請將 SalesFlow AI CRM 說明、FAQ、價格表等 `.md` 或 `.txt` 檔放入此資料夾，"
                "然後呼叫 `POST /admin/reindex`。\n",
                encoding="utf-8",
            )
    docs: list[Document] = []
    exts = {".md", ".txt", ".markdown"}
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in exts:
            continue
        try:
            docs.extend(TextLoader(str(path), encoding="utf-8").load())
        except Exception as e:  # noqa: BLE001
            logger.warning("Skip file %s: %s", path, e)
    return docs


def build_or_refresh_vectorstore() -> Chroma:
    settings = get_settings()
    base = settings.knowledge_path
    persist = settings.chroma_path
    persist.mkdir(parents=True, exist_ok=True)

    embeddings = OpenAIEmbeddings(
        api_key=settings.openai_api_key or None,
        model=settings.embedding_model,
    )

    documents = _load_documents(base)
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=120)
    splits = splitter.split_documents(documents) if documents else []

    if not splits:
        logger.warning("No documents indexed; RAG will return empty context.")

    return Chroma.from_documents(
        documents=splits,
        embedding=embeddings,
        persist_directory=str(persist),
    )


def get_retriever(k: int = 5):
    settings = get_settings()
    persist = settings.chroma_path
    embeddings = OpenAIEmbeddings(
        api_key=settings.openai_api_key or None,
        model=settings.embedding_model,
    )
    if not persist.exists() or not any(persist.iterdir()):
        return build_or_refresh_vectorstore().as_retriever(search_kwargs={"k": k})
    store = Chroma(
        persist_directory=str(persist),
        embedding_function=embeddings,
    )
    return store.as_retriever(search_kwargs={"k": k})


def retrieve_context(query: str, k: int = 5) -> str:
    retriever = get_retriever(k=k)
    docs = retriever.invoke(query)
    parts: list[str] = []
    for i, d in enumerate(docs, start=1):
        src = d.metadata.get("source", "unknown")
        parts.append(f"[{i}] ({src})\n{d.page_content}")
    return "\n\n".join(parts) if parts else "（知識庫尚無相關內容，請稍後上傳文件並重新索引。）"
