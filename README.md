# Personal Finance Tracker

AI-powered personal finance tracker with automatic transaction categorization and intelligent budget recommendations.

## Architecture

- **Backend**: FastAPI (Python) + Node.js microservices
- **Databases**: 
  - MongoDB: Transaction storage
  - Neo4j: Relationship intelligence  
  - Snowflake: Analytics warehouse
- **Frontend**: Next.js with TypeScript
- **Deployment**: Docker + Kubernetes

## Project Structure

```
finance-tracker/
├── backend/           # FastAPI backend
│   ├── app/          # Application code
│   ├── tests/        # Backend tests
│   └── config/       # Configuration files
├── frontend/         # Next.js frontend
│   ├── src/         # Source code
│   ├── public/      # Static assets
│   └── components/  # React components
├── database/        # Database configurations
│   ├── mongodb/     # MongoDB setup
│   ├── neo4j/       # Neo4j setup
│   └── snowflake/   # Snowflake configuration
├── docs/           # Documentation
└── scripts/        # Utility scripts
```

## Getting Started

1. Clone the repository
2. Set up environment variables
3. Start databases with Docker Compose
4. Run backend: `cd backend && uvicorn app.main:app --reload`
5. Run frontend: `cd frontend && npm run dev`