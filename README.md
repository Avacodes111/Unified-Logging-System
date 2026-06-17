# Unified Logging System

## Overview

Unified Logging System is a backend module designed to standardise log output across all modules of a platform. It enforces a single JSON schema for every log entry, automatically fills required fields like timestamp and module name, and stores entries in a queryable database.

The module solves a common problem in multi-module backends: each module logging events in a different format, making debugging and monitoring difficult. With a unified schema, every log entry — regardless of which module generated it — looks the same and can be traced consistently.

---

## Key Features

- Standardised JSON log schema across all modules
- Auto-filled fields: id, timestamp, module name
- SQLite-backed persistent log storage
- FastAPI-based REST API for log submission and retrieval
- Decorator support for auto-logging function calls
- Sample logs generated from three different modules

---

## Log Schema

Every log entry follows this structure:

```
{
  "id": "uuid-v4-string",
  "module": "evaluation",
  "event": "score_generated",
  "timestamp": "2026-06-14T04:03:32+00:00",
  "data": {
    "user_id": "USR_001",
    "score": 87
  }
}
```

---

## API Specification

### Endpoint

```
POST /log
```

### Request Payload

```
{
  "module_name": "evaluation",
  "event_type": "score_generated",
  "payload": { "user_id": "USR_001", "score": 87 }
}
```

### Response Payload

```
{
  "status": "logged",
  "entry": { "id": "...", "module": "evaluation", "event": "score_generated", "timestamp": "...", "data": {...} }
}
```

### Retrieve Logs

```
GET /logs?module=evaluation&limit=50
```

---

## Running the Application

### Install Dependencies

```
pip install fastapi uvicorn
```

### Start the API Server

```
uvicorn api:app --reload
```

### Access Interactive API Documentation

```
http://127.0.0.1:8000/docs
```

### Use the Logger Directly in Python

```
from logger import UnifiedLogger

logger = UnifiedLogger("my_module")
logger.log("api_called", {"endpoint": "/submit"})
```

---

## Sample Logs

Run the sample script to generate logs from three modules — evaluation, submission, and auth:

```
python generate_sample_logs.py
```

---

## Project Structure

```
unified-logging-system/
│
├── logger.py
├── api.py
├── generate_sample_logs.py
└── README.md
```

---

## Technology Stack

- Python
- FastAPI
- SQLite
- Pydantic

---

## Future Enhancements

- Batch-commit mode for high-frequency logging
- Configurable event type validation
- Integration with cloud logging services
- Log retention and rotation policies
