
from langchain_ollama import ChatOllama

from app.vector_store import load_vector_store


# Connect to the locally installed Ollama model
llm = ChatOllama(
    model="qwen3.5:9b",
    temperature=0,
    reasoning=False,
    num_predict=300,
    keep_alive="10m"
)


# Load the existing FAISS index
vector_store = load_vector_store()


# Standard response when information is unavailable
NOT_FOUND_MESSAGE = (
    "I could not find this information in the available hospital documents."
)


# Map question topics to document filename keywords
DOCUMENT_TOPICS = {
    "admission": [
        "admission",
        "admit",
        "registration"
    ],
    "billing": [
        "billing",
        "payment",
        "charges",
        "bill"
    ],
    "discharge": [
        "discharge"
    ],
    "appointment": [
        "appointment",
        "scheduling",
        "schedule"
    ],
    "emergency": [
        "emergency",
        "ambulance"
    ]
}


def detect_document_topic(question):

    question_lower = question.lower()

    for topic, keywords in DOCUMENT_TOPICS.items():

        if any(keyword in question_lower for keyword in keywords):
            return topic

    return None


def ask_llm(question):

    # Step 1: Retrieve relevant document chunks
    retrieved_docs = vector_store.similarity_search(
        question,
        k=10
    )

    if not retrieved_docs:
        return {
            "answer": NOT_FOUND_MESSAGE,
            "sources": []
        }

    # Step 2: Identify the document topic
    topic = detect_document_topic(question)

    # Step 3: Filter unrelated documents when a topic is identified
    if topic:

        keywords = DOCUMENT_TOPICS[topic]

        filtered_docs = [
            doc for doc in retrieved_docs
            if any(
                keyword in doc.metadata.get("source", "").lower()
                for keyword in keywords
            )
        ]

        retrieved_docs = filtered_docs

    # Do not answer using unrelated documents
    if not retrieved_docs:
        return {
            "answer": NOT_FOUND_MESSAGE,
            "sources": []
        }

    # Step 4: Prepare context from retrieved documents
    context_parts = []

    for index, doc in enumerate(retrieved_docs, start=1):

        source = doc.metadata.get("source", "Unknown document")
        page = doc.metadata.get("page", "Unknown page")

        context_parts.append(
            f"""
Document {index}
Source: {source}
Page: {page}
Content:
{doc.page_content}
"""
        )

    context = "\n".join(context_parts)

    # Step 5: Create a focused RAG prompt
    prompt = f"""
You are a hospital knowledge assistant.

Answer the user's question using ONLY the document context.

STRICT RULES:

1. Answer directly and clearly.
2. Use simple, professional language.
3. Do not use general knowledge.
4. Do not invent hospital policies or procedures.
5. Do not combine unrelated policies.
6. Include only facts explicitly supported by the context.
7. For summary questions, summarize the relevant information
   from the provided documents.
8. Do not add assumptions or recommendations.
9. Do not show internal reasoning.
10. If the answer is unavailable, respond with exactly:

{NOT_FOUND_MESSAGE}

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

FINAL ANSWER:
"""

    # Step 6: Generate the answer using local Qwen
    try:
        response = llm.invoke(prompt)

    except Exception as error:
        print("Ollama generation error:", error)

        return {
            "answer": (
                "The local AI model could not generate a response. "
                "Please check whether Ollama is running and try again."
            ),
            "sources": []
        }

    # Step 7: Safely extract the generated answer
    content = response.content

    if isinstance(content, list):

        answer = " ".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
        ).strip()

    else:
        answer = str(content).strip()

    # Step 8: Handle empty or unavailable answers
    if not answer:
        return {
            "answer": (
                "The local AI model returned an empty response. "
                "Please try again."
            ),
            "sources": []
        }

    if NOT_FOUND_MESSAGE.lower() in answer.lower():
        return {
            "answer": NOT_FOUND_MESSAGE,
            "sources": []
        }

    # Step 9: Collect unique source references
    sources = []

    for doc in retrieved_docs:

        source = {
            "source": doc.metadata.get("source", "Unknown document"),
            "page": doc.metadata.get("page", "Unknown page")
        }

        if source not in sources:
            sources.append(source)

    # Step 10: Return the answer and sources
    return {
        "answer": answer,
        "sources": sources
    }
