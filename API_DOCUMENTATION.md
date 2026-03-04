# API Documentation

Complete API reference for the AI Knowledge Base system.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

All endpoints (except auth endpoints) require JWT authentication.

### Headers
```
Authorization: Bearer <access_token>
```

---

## Authentication Endpoints

### Register User
```http
POST /api/v1/auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123",
  "full_name": "John Doe"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Login
```http
POST /api/v1/auth/login?email=user@example.com&password=password123
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### Refresh Token
```http
POST /api/v1/auth/refresh
```

**Request Body:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

---

## User Endpoints

### Get Current User
```http
GET /api/v1/users/me
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Update Current User
```http
PUT /api/v1/users/me
```

**Request Body:**
```json
{
  "email": "newemail@example.com",
  "username": "newusername",
  "full_name": "Jane Doe",
  "password": "newpassword123"
}
```

**Response:** `200 OK`

---

## Document Endpoints

### Upload Document
```http
POST /api/v1/documents/upload
```

**Request:** `multipart/form-data`
- `file`: File to upload (PDF, DOCX, or TXT)

**Response:** `201 Created`
```json
{
  "document_id": 1,
  "filename": "document.pdf",
  "status": "processing",
  "message": "Document uploaded successfully and is being processed"
}
```

### List Documents
```http
GET /api/v1/documents?page=1&page_size=10
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 10, max: 100)

**Response:** `200 OK`
```json
{
  "documents": [
    {
      "id": 1,
      "filename": "uuid_document.pdf",
      "original_filename": "document.pdf",
      "file_size": 1024000,
      "file_type": "pdf",
      "status": "completed",
      "chunk_count": 15,
      "created_at": "2024-01-01T00:00:00Z",
      "processed_at": "2024-01-01T00:01:00Z"
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 10
}
```

### Get Document
```http
GET /api/v1/documents/{document_id}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "filename": "uuid_document.pdf",
  "original_filename": "document.pdf",
  "file_size": 1024000,
  "file_type": "pdf",
  "status": "completed",
  "chunk_count": 15,
  "created_at": "2024-01-01T00:00:00Z",
  "processed_at": "2024-01-01T00:01:00Z"
}
```

### Delete Document
```http
DELETE /api/v1/documents/{document_id}
```

**Response:** `204 No Content`

---

## Chat Endpoints

### Query Documents
```http
POST /api/v1/chat/query
```

**Request Body:**
```json
{
  "question": "What is the main topic of the document?",
  "conversation_id": 1,
  "document_ids": [1, 2]
}
```

**Fields:**
- `question`: The question to ask (required)
- `conversation_id`: ID of existing conversation (optional, creates new if not provided)
- `document_ids`: List of document IDs to search (optional, searches all if not provided)

**Response:** `200 OK`
```json
{
  "answer": "Based on the documents, the main topic is...",
  "conversation_id": 1,
  "message_id": 2,
  "sources": [
    {
      "document_id": 1,
      "filename": "document.pdf",
      "chunk_content": "Relevant excerpt from the document...",
      "similarity_score": 0.89
    }
  ],
  "processing_time": 2.5
}
```

### List Conversations
```http
GET /api/v1/chat/conversations
```

**Response:** `200 OK`
```json
{
  "conversations": [
    {
      "id": 1,
      "user_id": 1,
      "title": "Document Analysis Questions",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:05:00Z"
    }
  ],
  "total": 1
}
```

### Get Conversation
```http
GET /api/v1/chat/conversations/{conversation_id}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Document Analysis Questions",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:05:00Z",
  "messages": [
    {
      "id": 1,
      "conversation_id": 1,
      "role": "user",
      "content": "What is the main topic?",
      "created_at": "2024-01-01T00:00:00Z"
    },
    {
      "id": 2,
      "conversation_id": 1,
      "role": "assistant",
      "content": "The main topic is...",
      "sources": "[{\"document_id\": 1, ...}]",
      "created_at": "2024-01-01T00:00:05Z"
    }
  ]
}
```

### Delete Conversation
```http
DELETE /api/v1/chat/conversations/{conversation_id}
```

**Response:** `204 No Content`

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Error message describing what went wrong"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Not enough privileges"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error occurred"
}
```

---

## Rate Limiting

- Default: 60 requests per minute per user
- Configurable via `RATE_LIMIT_PER_MINUTE` environment variable

---

## File Upload Limits

- Maximum file size: 50MB (configurable)
- Supported formats: PDF, DOCX, TXT
- Configurable via `MAX_FILE_SIZE_MB` and `ALLOWED_EXTENSIONS`

---

## Pagination

List endpoints support pagination:
- `page`: Page number (starts at 1)
- `page_size`: Items per page (max 100)

---

## Interactive Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## Example Usage

### Python (httpx)
```python
import httpx

async with httpx.AsyncClient() as client:
    # Login
    response = await client.post(
        "http://localhost:8000/api/v1/auth/login",
        params={"email": "user@example.com", "password": "password123"}
    )
    token = response.json()["access_token"]
    
    # Upload document
    headers = {"Authorization": f"Bearer {token}"}
    files = {"file": open("document.pdf", "rb")}
    response = await client.post(
        "http://localhost:8000/api/v1/documents/upload",
        headers=headers,
        files=files
    )
    
    # Query
    response = await client.post(
        "http://localhost:8000/api/v1/chat/query",
        headers=headers,
        json={"question": "What is this about?"}
    )
    print(response.json()["answer"])
```

### cURL
```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login?email=user@example.com&password=password123"

# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer <token>" \
  -F "file=@document.pdf"

# Query
curl -X POST "http://localhost:8000/api/v1/chat/query" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this about?"}'
```
