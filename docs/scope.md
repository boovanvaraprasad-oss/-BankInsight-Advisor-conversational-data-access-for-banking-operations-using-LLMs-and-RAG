# BankInsight Advisor: Project Scope

## Goal
A chatbot that lets non-technical banking operations staff ask questions
in plain English and get accurate answers, grounded in the bank's data,
with the SQL and the data table shown as evidence.

## Users
Settlement operations staff, risk teams, managers and business analysts.
Each user sees only the data inside their allowed scope.

## Dataset
banking_operations_01.csv: securities trade settlement data.
- 159,777 trades, 36 columns, 1 Jan 2021 to 28 Dec 2024
- One row per trade; key outcome column is settlement_failed (0 or 1)
- Covers trades, settlement markets, counterparties, instruction checks
  and risk flags
- Does not contain deposits, loans, branches, customers or accounts

## How it works (pipeline, from the mentor's diagram)
POST /v1/ask with a question and a bearer token:
1. Auth: validate the JWT and extract the user's scope (RBAC)
2. Intent: the LLM extracts a QueryIntent using catalog IDs only;
   if the question is ambiguous or the metric is unknown, ask one
   clarifying question and stop
3. Retrieval: hybrid search (vector + keyword) returns metrics, views
   and example queries
4. Code resolves the time window and applies the RBAC filters
5. The LLM generates SQL over the retrieved views only
6. Validator (sqlglot): SELECT only, table allowlist, LIMIT
7. Execute on the mart with a read-only role, row-level security and
   a timeout; if there are no rows, say so
8. The LLM writes the answer from the rows and metric definitions only
9. Numeric check: every figure in the answer must appear in the rows;
   otherwise the response is blocked and flagged for review
10. Write an audit record
11. Return the answer, the SQL, the data table and the as-of date

## In scope
- Natural language questions about the provided dataset
- Intent extraction with a metric catalog and clarifying questions
- Hybrid retrieval over metrics, views and example queries
- Text-to-SQL with strict validation (SELECT only, allowlist, LIMIT)
- Role-based access control: users see only their allowed scope
  (scope column to be confirmed with the mentor, likely settlement_market)
- JWT login and an audit log
- Numeric check on every answer
- Interactive web interface (HTML/CSS/JavaScript with Chart.js)
  showing the answer, a table, charts and the SQL used

## Out of scope (will NOT be built)
- Modifying or deleting any data (read-only by design, for safety)
- Real-time connection to live bank systems
- Training or fine-tuning a model
- Voice input
- Data other than the provided dataset, unless more files are supplied

## Key rule
Every number in an answer must come from the database rows,
never from the LLM's own knowledge.