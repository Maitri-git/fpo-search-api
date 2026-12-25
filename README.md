# FPO Search API

A backend search API built with **Python, FastAPI, PostgreSQL, and SQLAlchemy** to search and retrieve Farmer Producer Organisation (FPO) records efficiently.

The project demonstrates full-text search, filtering, sorting, cursor-based pagination, database indexing, automated API testing, and performance benchmarking over **100,000 synthetic FPO records**.

## Project Overview

The FPO Search API provides an efficient way to search and retrieve information about Farmer Producer Organisations.

The system supports:

- Full-text search across FPO information.
- Filtering by state, district, crop, and member count.
- Sorting records in ascending or descending order.
- Cursor-based pagination for navigating large datasets.
- Input validation and meaningful error responses.
- Database indexing for efficient data retrieval.
- Automated API testing and performance benchmarking.

**Note:** The dataset contains synthetically generated records for development and testing purposes. It does not represent verified real-world FPO registrations.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Backend programming language |
| FastAPI | Building REST API endpoints |
| PostgreSQL 19 | Relational database |
| SQLAlchemy | Database ORM and query construction |
| Faker | Generating synthetic FPO records |
| Pydantic | API response validation and serialization |
| Pytest | Automated testing |
| HTTPX | HTTP requests and performance testing |
| Uvicorn | Running the FastAPI application |
| Alembic | Database schema migrations and version control |

## Project Structure

```text
fpo-search-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── test_db.py
│   ├── create_tables.py
│   ├── generate_data.py
│   └── routers/
│       └── fpos.py
│
├── tests/
│   └── test_api.py
│
├── migrations/
│   ├── env.py
│   └── versions/
│       └── 39878133b597_create_fpo_table_and_indexes.py
│
├── data/
│
├── submission_evidence/
│   └── index_performance.png
│
├── .env
├── .gitignore
├── alembic.ini
├── requirements.txt
├── performance_test.py
└── README.md
```

## Database Design

The application uses PostgreSQL to store FPO records.

Each FPO record contains:

- `id` – Unique identifier.
- `name` – FPO name.
- `registration_number` – Unique registration identifier.
- `state` – State.
- `district` – District.
- `village` – Village.
- `primary_crop` – Primary crop.
- `member_count` – Number of members.
- `description` – FPO description.
- `search_vector` – Generated PostgreSQL full-text search vector.
- `created_at` – Record creation timestamp.

### Dataset Generation

The Faker library is used to generate 100,000 synthetic FPO records.

Records are inserted in batches of 5,000 to make data generation more manageable.

### Database Indexing

Indexes are created to support efficient searching and sorting.

- GIN index on `search_vector` for full-text search.
- B-tree index on `state`.
- B-tree index on `district`.
- B-tree index on `primary_crop`.
- Composite B-tree index on `name` and `id`.
- Primary key and unique registration number indexes.

## API Endpoints

### 1. Homepage

`GET /`

Checks whether the application is running.

Example response:

```json
{
  "message": "FPO Search API is running!",
  "docs": "/docs"
}
```

### 2. Health Check

`GET /health`

Checks the health of the API.

Example response:

```json
{
  "status": "healthy"
}
```

### 3. FPO Search

`GET /fpos/`

The main endpoint supports searching, filtering, sorting, and cursor-based pagination.

#### Query Parameters

| Parameter | Description |
|---|---|
| `q` | Full-text search query |
| `state` | Filter by state |
| `district` | Filter by district |
| `crop` | Filter by primary crop |
| `min_members` | Minimum member count |
| `max_members` | Maximum member count |
| `sort_by` | Sort field: id, name, member_count, created_at |
| `order` | asc or desc |
| `limit` | Number of records per page (1–100) |
| `cursor` | Cursor returned by the previous response |

#### Example Requests

**Get FPO records:**

```http
GET /fpos/?limit=20
```

**Full-text search:**

```http
GET /fpos/?q=Mango
```

**Filter by state:**

```http
GET /fpos/?state=Gujarat
```

**Filter by member count:**

```http
GET /fpos/?min_members=500&max_members=2000
```

**Combined search and filters:**

```http
GET /fpos/?q=Mango&state=Gujarat&min_members=500&sort_by=id&order=asc&limit=20
```

**Sort by member count:**

```http
GET /fpos/?sort_by=member_count&order=desc&limit=10
```

#### Example Response

```json
{
  "total": 100000,
  "limit": 10,
  "next_cursor": "encoded_cursor_value",
  "items": [
    {
      "id": 21541,
      "name": "Pall Group Farmers Producer Organisation",
      "registration_number": "FPO-SYN-021541",
      "state": "Gujarat",
      "district": "Example District",
      "village": "Example Village",
      "primary_crop": "Mango",
      "member_count": 500,
      "description": "Synthetic FPO description",
      "created_at": "2026-12-01T10:00:00"
    }
  ]
}
```

*The example response is illustrative; actual generated values may differ.*

## Search and Pagination Implementation

### Full-Text Search

PostgreSQL's full-text search functionality is used to search across FPO names, locations, crops, and descriptions.

The `tsvector` data type stores searchable text, while `websearch_to_tsquery()` processes the user's search query.

A GIN index is used on the search vector to support efficient full-text searching.

### Filtering

The API supports combining multiple filters in a single request.

State, district, and crop filters use case-insensitive matching. Member count filters support minimum and maximum values.

### Sorting

Records can be sorted by:

- ID
- Name
- Member count
- Creation date

Both ascending and descending sorting are supported.

### Cursor-Based Pagination

The API uses cursor-based pagination instead of relying on large offset values.

The cursor contains the last record's sort value and ID, encoded using URL-safe Base64.

The ID acts as a secondary sorting key to maintain a stable record order when multiple records share the same sort value.

This helps navigate large datasets without repeatedly skipping earlier records.

## Installation and Setup

### Prerequisites

- Python 3.12
- PostgreSQL 19
- Git

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd fpo-search-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Install dependencies

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

Create a database named:

```sql
CREATE DATABASE fpo_search_db;
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fpo_search_db
DB_USER=postgres
DB_PASSWORD=YOUR_POSTGRES_PASSWORD
API_KEY=YOUR_SECRET_API_KEY
```
The API uses API-key authentication for protected endpoints.

- The `/fpos/` endpoint requires an API key.
- Pass the key through the `X-API-Key` request header.
- The `/` and `/health` endpoints are publicly accessible.

Generate your own secret API key and store it in `.env`. Never commit `.env` or expose your credentials on GitHub.

Replace the password placeholder with your local PostgreSQL password.

**Important:** Never commit `.env` or database credentials to GitHub.

### 6. Apply Database Migrations

The project uses Alembic to manage database schema changes and maintain migration history.

Run:

```bash
.venv\Scripts\python.exe -m alembic upgrade head
```

This applies all available migrations and creates the required database tables and indexes.

To check the current migration version:

```bash
.venv\Scripts\python.exe -m alembic current
```
```

### 7. Generate synthetic FPO data

```bash
.venv\Scripts\python.exe -m app.generate_data
```

The generator creates 100,000 synthetic records.

### 8. Start the API server

```bash
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive Swagger documentation:

`http://127.0.0.1:8000/docs`

## Testing

The project uses Pytest and FastAPI's TestClient for automated API testing.

Run the tests using:

```bash
.venv\Scripts\python.exe -m pytest tests/ -v
```

### Test Coverage

The test suite covers:

1. Homepage endpoint.
2. Health check endpoint.
3. Retrieving FPO records.
4. Invalid sorting field.
5. Invalid sorting order.
6. Invalid member count range.
7. Invalid pagination cursor.
8. Full-text search.
9. Combined state and member count filtering.
10. Ascending sorting.
11. Cursor pagination without duplicate records across consecutive pages.

### Test Results


**Latest test execution:**

- Total tests: 11
- Passed: 11
- Failed: 0
- Execution time: 1.17 seconds

All 11 automated API tests passed, covering endpoint functionality, authentication, search, filtering, sorting, cursor pagination, and error handling.

## Performance Benchmarking

A separate performance testing script, `performance_test.py`, measures API response times using HTTPX.

It performs 10 requests per endpoint after a warm-up request.

Run the benchmark while the API server is running:

```bash
.venv\Scripts\python.exe performance_test.py
### Database Index Performance (EXPLAIN ANALYZE)

PostgreSQL query execution was analyzed using `EXPLAIN (ANALYZE, BUFFERS)`.

Test query:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM fpos
WHERE registration_number = 'FPO-SYN-021541';
```

Verified query plan:

- Index used: `fpos_registration_number_key`
- Scan type: Index Scan
- Records returned: 1
- Planning time: 2.288 ms
- Execution time: **0.452 ms**

The query successfully used the unique B-tree index on `registration_number`, demonstrating indexed retrieval well below the 100 ms target.

The execution plan screenshot is available in `submission_evidence/index_performance.png`.
```

### Recorded Results

| Endpoint scenario | Average response time |
|---|---:|
| Default FPO listing | 216.86 ms |
| Full-text search | 210.23 ms |
| State and member filtering | 256.21 ms |

These measurements were recorded locally and include HTTP client and application overhead. They are indicative benchmark results, not production performance guarantees.

## Error Handling

The API uses centralized exception handlers to return consistent JSON error responses.

Errors follow this structure:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": []
  }
}
```

The API handles:

- Invalid query parameters.
- Invalid sorting fields and sorting orders.
- Invalid pagination cursors.
- Missing or incorrect API keys.
- Unexpected internal server errors.

HTTP status codes are used to distinguish client errors from server errors.

## Future Improvements

- Add more advanced search options.
- Introduce additional query optimizations for broader search workloads.
- Add monitoring and structured logging.
- Deploy the API to a cloud platform.
- Expand integration and load testing.

## Conclusion

The FPO Search API demonstrates how a scalable backend search service can be designed using FastAPI and PostgreSQL.

The project implements full-text search, multiple filters, sorting, cursor-based pagination, database indexing, automated testing, and performance benchmarking over 100,000 synthetic FPO records.

It provides a foundation for building efficient data retrieval systems for large datasets.