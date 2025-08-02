from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from config import *
from milvus import MilvusClient
from embeddings import embed_sentences_chunk

app = FastAPI()

# Create MilvusClient instance
milvus_client = MilvusClient(MILVUS_USERNAME, 
                             MILVUS_PASSWORD, 
                             MILVUS_HOST, 
                             MILVUS_PORT, 
                             MILVUS_DATABASE_NAME)


def generate_answer(chunk_text: str, question: str, model="gpt-3.5-turbo") -> str:
    prompt = f"""
        You are an AI assistant. Answer the user's question based only on the following context.

        Context:
        \"\"\"
        {chunk_text}
        \"\"\"

        Question: {question}
        Answer:
    """

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=256,
    )
    return response.choices[0].message.content.strip()


@app.post("/predict")
def predict(
        input: str
):
    results = milvus_client.search_by_embedding(MILVUS_COLLECTION_NAME, embed_sentences_chunk([input])[0])
    answer = generate_answer(results[0].get('text'), input)
    return answer

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app_predict:app", host="0.0.0.0", port=8002)