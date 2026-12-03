import os
import json
from groq import Groq
from typing import cast
from project.models import *
from project.database import *
from dotenv import load_dotenv
from sqlmodel import SQLModel, select
from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager

load_dotenv()
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(lifespan=lifespan)

@app.post('/entries')
def create_entry(session: SessionDep, entry: LedgerEntryCreate) -> LedgerEntry:
    db_entry = LedgerEntry.model_validate(entry)
    session.add(db_entry)
    session.commit()
    session.refresh(db_entry)
    return db_entry

@app.get('/entries')
def read_entry(session: SessionDep, offset: int = 0, limit: int = 10) -> list[LedgerEntry]:
    entries = session.exec(select(LedgerEntry).offset(offset).limit(limit)).all()
    return cast(list[LedgerEntry], entries)

@app.post('/entries/ai')
def create_entry_from_ai(prompt: PromptRequest, session: SessionDep):
    completion = client.chat.completions.create(
        model = 'openai/gpt-oss-120b',
        messages = [
            {'role': 'system', 'content': 'You are a data extraction bot. '
            'Extract the customer name, amount, and description. '
            'You must respond with ONLY a valid JSON object. '
            'Do not include markdown, code blocks, or any conversational text. '
            'Format: {"customer_name": "string", "amount": float, "description": "string"}'},
            {'role': 'user', 'content': prompt.text}
        ],
        temperature=0,
        response_format={'type': 'json_object'}
    )

    response: str = completion.choices[0].message.content # type: ignore

    entry = json.loads(response)
    db_entry = LedgerEntry.model_validate(entry)
    session.add(db_entry)
    session.commit()
    session.refresh(db_entry)
    return db_entry

@app.patch('/entries/{entry_id}/pay')
def mark_paid(session: SessionDep, entry_id: int):
    db_entry = session.get(LedgerEntry, entry_id)
    if db_entry is None:
        raise HTTPException(status_code=404, detail='Not found')
    db_entry.is_paid = True
    session.add(db_entry)
    session.commit()
    session.refresh(db_entry)
    return db_entry

@app.patch('/entries/{entry_id}')
def update_entry(session: SessionDep, entry_id: int, entry_update: LedgerEntryUpdate):
    db_entry = session.get(LedgerEntry, entry_id)
    if db_entry is None:
        raise HTTPException(status_code=404, detail='Not found')
    update_data = entry_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_entry, key, value)

    session.add(db_entry)
    session.commit()
    session.refresh(db_entry)
    return db_entry

@app.delete('/entries/{entry_id}/delete')
def delete_entry(session: SessionDep, entry_id: int):
    db_entry = session.get(LedgerEntry, entry_id)
    if db_entry is None:
        raise HTTPException(status_code=404, detail='Not found')
    session.delete(db_entry)
    session.commit()
    return {'message': 'Entry deleted successfully'}

@app.post('/entries/ask')
def chat_with_ledger(session: SessionDep, request: QuestionRequest):
    unpaid_entries = session.exec(select(LedgerEntry).where(LedgerEntry.is_paid == False)).all()

    context = ''
    for unpaid_entry in unpaid_entries:
        context += f'Customer: {unpaid_entry.customer_name}, Amount: {unpaid_entry.amount}, Description: {unpaid_entry.description}\n'

    completion = client.chat.completions.create(
        model = 'openai/gpt-oss-120b',
        messages = [
            {'role': 'system', 'content': "You are a helpful accounting assistant. "
            "Use ONLY the provided context to answer the user's question. "
            "If the answer is not in the context, say "
            "'I don't have enough data to answer that.'"},
            {'role': 'user', 'content': 'Here is the data:\n' + context + '\n\nQuestion: ' + request.question}
        ],
        temperature=0
    )

    response: str = completion.choices[0].message.content

    return {'answer': response}