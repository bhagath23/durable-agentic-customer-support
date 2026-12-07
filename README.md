# Durable Agentic Customer Support System

**Human-in-the-Loop | Intelligent Internet Search | Durable Execution | Agentic AI**

An end-to-end agentic AI customer support system that autonomously investigates customer issues, retrieves internal business data, searches the internet and involves human administrators in sensitive financial decisions.

## Key Features

- Human-in-the-Loop approval for financial operations.
- Intelligent internal, external and hybrid search.
- Persistent LangGraph workflow checkpoints.
- Interrupt and resume execution.
- Idempotent refund processing.
- Transaction recovery mechanisms.
- Input guardrails and prompt injection detection.
- JWT authentication and role-based access control.
- Dedicated customer and administrator portals.
- Automatic customer status updates.
- Automated API, agent and Selenium testing.

## System Architecture

![System Architecture](docs/architecture/system-design.png)

## Human-in-the-Loop (HITL)

The agent investigates refund requests and validates eligibility using deterministic business rules. Instead of executing sensitive financial operations independently, it pauses execution and requests human approval.

An administrator reviews the request and approves or rejects it. The agent then resumes its persisted workflow and communicates the outcome to the customer.

![Human-in-the-Loop](docs/architecture/human-in-the-loop.png)

## Intelligent Internet Search

The agent dynamically selects an appropriate retrieval strategy based on the customer's request.

| Search Mode | Description |
|---|---|
| Internal | Retrieves customer, order, payment and shipping records from PostgreSQL. |
| External | Searches the internet using Tavily. |
| Hybrid | Combines internal business data with relevant external information. |

External search responses include source links when available.

![Intelligent Internet Search](docs/architecture/intelligent-search.png)

## Agentic Workflow

LangGraph orchestrates issue classification, conditional routing, information retrieval, business rule validation, human approval and response generation.

![Agentic Workflow](docs/architecture/agentic-workflow.png)

## Guardrails and Security

The system uses deterministic input checks and LLM-based scope classification to detect potentially unsafe or out-of-scope requests.

- Prompt injection detection.
- Customer support scope validation.
- Unauthorized action prevention.
- Customer data ownership validation.
- JWT authentication.
- Argon2 password hashing.
- Role-based access control.

![Guardrails Architecture](docs/architecture/guardrails.png)

## Durable Execution and Recovery

- PostgreSQL-backed workflow checkpoints.
- Human interruption and resumption.
- Configurable retries for selected agent nodes.
- Order-specific refund idempotency keys.
- Persistent conversation records.
- Manually triggered transaction recovery.
- Sequential duplicate refund prevention.

![Durable Execution](docs/architecture/durable-execution.png)

## Application Screenshots

### Customer Login

![Customer Login](docs/screenshots/customer-login.png)

### Customer Orders Dashboard

![Customer Dashboard](docs/screenshots/customer-dashboard.png)

### Customer Support Chat

![Customer Support](docs/screenshots/customer-support-chat.png)

### Intelligent Internet Search

![Internet Search](docs/screenshots/internet-search.png)

### Refund Awaiting Human Approval

![Pending Approval](docs/screenshots/refund-approval-pending.png)

### Administrator Dashboard

![Admin Dashboard](docs/screenshots/admin-dashboard.png)

### Successful Refund

![Refund Approved](docs/screenshots/refund-approved.png)

## Technology Stack

| Layer | Technology |
|---|---|
| Agentic AI | LangGraph, LangChain |
| Language Model | Ollama, Llama 3.2 3B |
| Internet Search | Tavily |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy |
| Database Migrations | Alembic |
| Frontend | React, Vite, Axios |
| Authentication | JWT, Argon2 |
| Testing | Pytest, HTTPX, Postman, Selenium |
| Infrastructure | Docker |

## Project Structure

```text
durable-agentic-customer-support/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   ├── api/
│   │   ├── database/
│   │   ├── security/
│   │   └── services/
│   ├── alembic/
│   ├── tests/
│   ├── agent_tests/
│   ├── e2e_tests/
│   └── requirements.txt
├── frontend/
├── admin-frontend/
├── docs/
│   ├── architecture/
│   ├── screenshots/
│   └── demo/
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python
- Node.js and npm
- Docker Desktop
- Ollama
- Tavily API key

### Language Model

```bash
ollama pull llama3.2:3b
```

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Start PostgreSQL and configure the required environment variables before initializing the database.

```bash
alembic upgrade head
```

Populate the database using the demo data seed scripts and configure authentication.

```bash
python seed_auth.py
python -m uvicorn app.main:app --reload
```

### Customer Frontend

```bash
cd frontend
npm ci
npm run dev
```

### Admin Frontend

```bash
cd admin-frontend
npm ci
npm run dev
```

| Service | URL |
|---|---|
| Customer Portal | http://localhost:5173 |
| Admin Portal | http://localhost:5174 |
| API Documentation | http://localhost:8000/docs |

## Testing

The project includes API testing, agent workflow testing, refund safety testing, retry testing and Selenium browser automation.

### Backend and Agent Tests

```bash
python -m pytest tests agent_tests -v
```

### Selenium End-to-End Testing

```bash
python -m pytest e2e_tests/test_login.py -v
```

Configure the required customer and administrator password environment variables before running Selenium.

| Selenium Test | Result |
|---|---|
| Valid customer login | Passed |
| Invalid customer login | Passed |
| Valid administrator login | Passed |
| Invalid administrator login | Passed |

Manual end-to-end testing also verified refund approval, rejection, sequential duplicate prevention and automatic customer updates.

## Engineering Challenges

- Designing persistent and interruptible agentic workflows.
- Combining internal business data with external internet information.
- Separating AI reasoning from deterministic financial operations.
- Preventing duplicate refund transactions.
- Enforcing human oversight.
- Synchronizing customer and administrator interfaces.

## Limitations and Future Improvements

- Simulated payment provider rather than a live payment gateway.
- Additional concurrency protection for approval creation.
- Final end-to-end backend restart verification.
- Automated transaction recovery.
- Conversational memory integration.
- Separate refund status inquiry classification.
- Production deployment and security hardening.

## Author

**Bhagath Naidu**

An AI engineering portfolio project focused on agentic workflows, human oversight, intelligent information retrieval and reliable business operations.