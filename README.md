# Superset Dashboard Generator

A proof-of-concept application that generates interactive Superset dashboards from natural language requirements using LLM technology.

## Architecture

- **Frontend**: React TypeScript application
- **Backend**: Python Flask API
- **Dashboard Engine**: Apache Superset (Docker)
- **LLM**: OpenAI GPT-4 (GPT-5 when available)

## Quick Start

### Prerequisites

- Node.js and npm
- Python 3.8+
- Docker Desktop
- OpenAI API key

### Setup

1. **Clone and navigate to project**
   ```bash
   cd d:\react-projects\superset-app
   ```

2. **Start Superset**
   ```bash
   docker-compose up -d
   ```
   Wait 2-3 minutes for initialization, then access at http://localhost:8088 (admin/admin)

3. **Setup Backend**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   
   # Create .env file with your OpenAI API key
   echo OPENAI_API_KEY=your-key-here > .env
   
   python app.py
   ```

4. **Setup Frontend**
   ```bash
   cd ../frontend
   npm install
   npm start
   ```

5. **Access Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000
   - Superset: http://localhost:8088

## Usage

1. Enter dashboard requirements in natural language
2. Optionally upload CSV files or requirement documents
3. Click "Generate Dashboard" to create Superset dashboard
4. Use chat interface to refine the dashboard
5. Export Superset JSON for production use

## Project Structure

```
superset-app/
├── frontend/           # React TypeScript app
├── backend/           # Python Flask API
│   ├── services/      # Business logic services
│   ├── utils/         # Utility functions
│   └── tests/         # Unit tests
├── docker/            # Docker configurations
├── data/              # Generated data files
└── docs/              # Documentation
```

## Development

### Adding New Features

1. Backend services are in `backend/services/`
2. Frontend components are in `frontend/src/components/`
3. API endpoints are defined in `backend/app.py`

### Testing

```bash
# Backend tests
cd backend
python -m pytest tests/

# Frontend tests
cd frontend
npm test
```

## Deployment

See `docs/deployment.md` for production deployment instructions.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request 
