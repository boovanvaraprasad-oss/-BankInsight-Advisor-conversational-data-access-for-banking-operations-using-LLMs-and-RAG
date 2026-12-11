# BankInsight Advisor: Project Scope

## Goal
A chatbot that lets non-technical banking staff ask questions in plain
English and get accurate answers from the bank's data.

## Users
Branch managers, operations staff, risk teams, business analysts.

## How it works (pipeline)
1. User asks a question in natural language
2. System retrieves relevant schema and banking knowledge (RAG)
3. LLM generates a SQL query using that context
4. Query is validated (read-only SELECT only)
5. Query runs on the database
6. LLM explains the result in plain business language

## In scope
- Natural language questions about the provided banking dataset
- Text-to-SQL generation with RAG over schema, glossary and examples
- SQL safety validation (SELECT only)
- Plain-language answers with figures, dates, products and branch codes
- Follow-up questions in the same conversation
- Simple chat interface showing the answer, a table and the SQL used

## Out of scope
- Modifying or deleting any data
- Real-time connection to live bank systems
- User login and role-based access
- Voice input

## Key rule
All numbers in an answer must come from the database result,
never from the LLM's own knowledge.