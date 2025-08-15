# Finance Tracker - Claude Development Notes

## Project Overview
AI-powered personal finance tracker with automatic transaction categorization and intelligent budget recommendations.

## Architecture
- **Backend**: Python FastAPI with multi-database architecture
- **Databases**: 
  - MongoDB: Transaction storage and user data
  - Neo4j: Merchant-category relationships and graph intelligence
  - Snowflake: Analytics data warehouse (optional for development)
- **Frontend**: Next.js with TypeScript and Tailwind CSS
- **Deployment**: Docker containers with docker-compose

## Development Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker and Docker Compose

### Quick Start
```bash
# Start databases
docker-compose up -d mongodb neo4j

# Backend setup
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend setup
cd frontend
npm install
npm run dev
```

### Environment Variables
Create `.env` file in root directory:
```
# MongoDB
MONGODB_URL=mongodb://financeuser:financepass@localhost:27017/finance_tracker?authSource=admin

# Neo4j
NEO4J_URL=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=financepass

# Snowflake (optional)
SNOWFLAKE_ACCOUNT=your_account
SNOWFLAKE_USER=your_user
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_WAREHOUSE=your_warehouse
SNOWFLAKE_DATABASE=your_database
SNOWFLAKE_SCHEMA=your_schema
```

### API Endpoints
- **POST** `/api/v1/transactions/upload` - Upload bank statements (CSV/PDF)
- **GET** `/api/v1/transactions/` - Get transactions with filtering
- **GET** `/api/v1/analytics/spending-summary/{user_id}` - Get spending summary
- **GET** `/api/v1/categories/suggestions/{merchant}` - Get category suggestions

### Testing Commands
```bash
# Backend tests
cd backend && pytest

# Frontend tests  
cd frontend && npm test

# Linting
cd backend && flake8 app/
cd frontend && npm run lint
```

### Development Notes
- Use MongoDB for fast transaction queries and flexible schema
- Use Neo4j for building merchant-category relationship intelligence
- Use Snowflake for complex analytics and historical trend analysis
- Frontend uses modern React patterns with TypeScript for type safety
- All file uploads are processed asynchronously for better UX

### Phase 1 Completion Status
- ✅ Project structure created
- ✅ Docker configuration setup
- ✅ FastAPI backend with database connections
- ✅ MongoDB, Neo4j, Snowflake service classes
- ✅ Transaction, Category, Analytics API endpoints
- 🔄 Next.js frontend initialization (in progress)
- ⏳ Environment configuration files

## Key Features Implemented
1. **Multi-format file upload** - CSV parsing with flexible column mapping
2. **Graph-based categorization** - Neo4j stores merchant-category relationships  
3. **Advanced analytics** - MongoDB aggregation pipelines for spending insights
4. **Scalable architecture** - Each database optimized for its specific use case

## Next Steps
- Complete frontend initialization
- Set up environment configuration
- Implement PDF parsing for bank statements
- Add machine learning categorization model
- Create interactive dashboard with charts