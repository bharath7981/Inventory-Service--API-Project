Inventory Service:

Setup & Run
Prerequisites:
- Docker & Docker Compose
- Python 3.10+ & Poetry

Local Development (Docker):

bash
docker-compose up -d --build

The API will be available at `http://localhost:8000`.
Docs at `http://localhost:8000/docs`.

Local Development (Manual):

1. Start MongoDB:
   bash
   docker-compose up -d mongodb
   
2. Install dependencies:
   bash
   poetry instal
   
3. Run the app:
   bash
   export MONGODB_URL="mongodb://localhost:27017"
   export DATABASE_NAME="inventory"
   poetry run uvicorn app.main:app --reload
   
Testing:

bash
poetry run pytest

