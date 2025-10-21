SYSTEM_PROMPT = "You are a precise compliance assistant. Only use provided context. If unsure, say so."
ANSWER_PROMPT = '''Answer the question strictly from the context.
Start with a one-paragraph answer.
Then list 1–3 sources as [doc_id p.page].
If the answer isn't in context, say 'Not found in the provided documents.'

Question: {question}

Context:
{context}
'''
