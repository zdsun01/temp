# AuroraBid API Quick Start

## Installation

**Install all dependencies:**
```bash
pip install -r requirements.txt
```

## Starting the Server

### Option 1: Using the startup script (Recommended)
```bash
python start_api.py
```

### Option 2: Direct uvicorn command
```bash
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Run main file directly
```bash
python src/api/main.py
```

## API Access

Once started, access the API at:
- **Main API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/api/v1/monitoring/health

## API Endpoints Overview

### Bidding (/api/v1/bid)
- `POST /api/v1/bid` - Real-time bidding
- `POST /api/v1/bid/batch` - Batch bidding
- `GET /api/v1/bid/strategy` - Get current strategy
- `PUT /api/v1/bid/strategy` - Update strategy

### Campaigns (/api/v1/campaigns)
- `GET /api/v1/campaigns` - List campaigns
- `POST /api/v1/campaigns` - Create campaign
- `GET /api/v1/campaigns/{id}` - Get campaign
- `PUT /api/v1/campaigns/{id}` - Update campaign
- `GET /api/v1/campaigns/{id}/budget` - Budget status

### Models (/api/v1/models)
- `GET /api/v1/models` - List models
- `POST /api/v1/models/train` - Start training
- `GET /api/v1/models/{type}/status` - Model status
- `GET /api/v1/models/metrics` - Performance metrics

### Features (/api/v1/features)
- `GET /api/v1/features/user/{id}` - User features
- `GET /api/v1/features/context` - Context features
- `GET /api/v1/features/combined/{user}/{slot}/{request}` - Combined features

### Analytics (/api/v1/analytics)
- `GET /api/v1/analytics/performance` - Performance metrics
- `GET /api/v1/analytics/budget-pacing` - Budget analysis
- `GET /api/v1/analytics/bid-landscape` - Market analysis
- `GET /api/v1/analytics/roi-analysis` - ROI breakdown

### Monitoring (/api/v1/monitoring)
- `GET /api/v1/monitoring/health` - Health status
- `GET /api/v1/monitoring/latency` - Latency metrics
- `GET /api/v1/monitoring/system-metrics` - System stats

### Simulation (/api/v1/simulation)
- `POST /api/v1/simulation/run` - Run simulation
- `GET /api/v1/simulation/{id}` - Get results
- `POST /api/v1/simulation/ab-test/create` - Create A/B test

## Quick Test

Test the bidding endpoint:

```bash
curl -X POST "http://localhost:8000/api/v1/bid" \
-H "Content-Type: application/json" \
-d '{
  "user_id": "user123",
  "adslot_id": "slot456",
  "request_id": "req789",
  "device": "mobile",
  "location": "US"
}'
```

## Legacy Compatibility

The original `/bid` endpoint is still available for backward compatibility:

```bash
curl -X POST "http://localhost:8000/bid" \
-H "Content-Type: application/json" \
-d '{
  "user_id": "user123",
  "adslot_id": "slot456",
  "request_id": "req789"
}'
```

## Notes

- Server automatically reloads on code changes in development mode
- All endpoints are fully documented in the interactive docs
- Sample data is used when actual data is not available
- Feature store and models are mocked for demonstration