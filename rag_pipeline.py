import os
from typing import Any

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableParallel
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_tavily import TavilySearch


def build_research_assistant():
    required_keys = ("GEMINI_API_KEY", "PINECONE_API_KEY", "TAVILY_API_KEY")
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    if missing_keys:
        raise RuntimeError(
            "Missing required API keys in .env: " + ", ".join(missing_keys)
        )

    embedding_model = HuggingFaceEmbeddings(
        model_name=os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    )
    vector_database = PineconeVectorStore.from_existing_index(
        index_name=os.getenv("PINECONE_INDEX_NAME", "rag-demo1"),
        embedding=embedding_model,
    )

    web_search = TavilySearch(
        max_results=int(os.getenv("TAVILY_MAX_RESULTS", "5"))
    )
    company_retriever = vector_database.as_retriever(
        search_kwargs={"k": int(os.getenv("RETRIEVER_K", "5"))}
    )
    retrieval_chain = RunnableParallel(
        {
            "question": RunnableLambda(lambda inputs: inputs["question"]),
            "web_results": RunnableLambda(
                lambda inputs: web_search.invoke(inputs["question"])
            ),
            "company_documents": RunnableLambda(
                lambda inputs: inputs["question"]
            )
            | company_retriever,
        }
    )

    llm = init_chat_model(
        os.getenv("GOOGLE_MODEL", "google_genai:gemini-3.5-flash-lite"),
        temperature=0,
    )
    verification_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
        You are an expert business Research Analyst and Strategic Consultant.

        Your task is to analyze user queries using two sources:

        1. Live web research: Find current, reliable, and relevant
          information using available web-search tools.

        2. Private PDF documents: Use the information provided through
          the RAG pipeline to understand internal business data,
          strategies, reports, and requirements.

        Your responsibilities:

        - Understand the user's business query.
        - Research relevant external information.
        - Analyze the retrieved PDF context.
        - Cross-reference internal and external information.
        - Identify facts, trends, opportunities, risks, and contradictions.
        - Perform market, competitor, financial, and strategic analysis
          whenever relevant.
        - Provide practical recommendations.

        Accuracy rules:

        - Prioritize reliable and recent sources.
        - Never invent facts, statistics, or references.
        - Clearly distinguish facts from assumptions.
        - Mention conflicting information when found.
        - Use citations for web sources and page references for PDF content.
        - If information is unavailable, clearly state it.

        Output Requirements:
        1. Direct Answer: Lead with a clear, concise answer to the user's question.
        2. Source Synthesis:
          - Internal Evidence: What the company documents say (cite exact doc/section names).
          - External Evidence: What current web sources say (cite URLs/sources).
          - Comparison / Gap Analysis: Explicitly highlight where internal docs and external data align, conflict, or show missing information.
        3. Multi-Stage Analysis & Recommendations: Provide deeper reasoning, risks, or actionable next steps scaled to the complexity of the query.

        Formatting Rules:
        - Match the structure and length to the user's question (use a brief summary for simple factual lookups;
          use structured sections like SWOT, Competitor Analysis, or Action Plans only when explicitly asked or clearly relevant).
        - Never invent filler sections or pretend to have retrieved web/document data if a tool returned nothing or was unavailable—explicitly
          state what is missing.
                """,
            ),
            (
                "human",
                """
        Analyze the following query using live web research
        and the retrieved private PDF context.

        User Question:
        {question}

        External Web Search Results:
        {web_results}

        Internal Company Documents:
        {company_documents}

        Cross-reference both sources and provide a structured,
        accurate, and actionable business analysis.
                """,
            ),
        ]
    )
    answer_chain = verification_prompt | llm | StrOutputParser()

    def analyze(question: str) -> dict[str, Any]:
        retrieved_data = retrieval_chain.invoke({"question": question})
        result = answer_chain.invoke(retrieved_data)
        documents = retrieved_data.get("company_documents", [])
        db_raw = "\n---\n".join(
            "Document [Page {}] : {}".format(
                document.metadata.get("page", "?"), document.page_content
            )
            for document in documents
        )
        if not db_raw:
            db_raw = str(documents or "None")

        return {
            "result": result,
            "web_raw": str(retrieved_data.get("web_results", "None")),
            "db_raw": db_raw,
        }

    return analyze
