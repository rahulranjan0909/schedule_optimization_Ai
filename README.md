# Multi-Agent Healthcare Optimization Platform

A Python and FastAPI demo for healthcare operations optimization using a simple multi-agent workflow:

1. Priority Classification Agent
2. Scheduling Optimization Agent
3. Insights Recommendation Agent
4. REST API endpoint
5. CSV-based demo workflow

## Architecture

```text
Patient Requests
       |
Priority Agent
       |
Scheduler Agent
       |
Optimization Engine
       |
Insights Agent
       |
Dashboard / API
```

## Project Structure

```text
app/
  main.py
  config.py
  models/
    schemas.py
  agents/
    priority_agent.py
    scheduler_agent.py
    insights_agent.py
  services/
    optimizer.py
    data_loader.py
  data/
    patient_requests.csv
    resources.csv
  output/
    optimized_schedule.csv
requirements.txt
.env
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Start the API

```bash
uvicorn app.main:app --reload
```

If `uvicorn` is not on your PATH, use:

```bash
python -m uvicorn app.main:app --reload
```

## AI Provider Configuration

The project is configured to use an open-source OpenAI-compatible API first. The default `.env` values target Ollama:

```env
AI_PROVIDER=open_source
OPEN_SOURCE_API_BASE=http://localhost:11434/v1
OPEN_SOURCE_API_KEY=ollama
OPEN_SOURCE_MODEL=llama3:latest
```

To run locally with Ollama:

```bash
ollama pull llama3
ollama serve
```

The agents automatically fall back to deterministic rules if the local model is not running.

Later, switch to Azure OpenAI by changing `.env`:

```env
AI_PROVIDER=azure
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_DEPLOYMENT=your-deployment-name
AZURE_OPENAI_API_VERSION=2024-10-21
```

## API Endpoint

```text
GET /optimize
```

The endpoint reads the sample patient and resource datasets, classifies priorities, generates a schedule, writes `app/output/optimized_schedule.csv`, and returns the classified patients, optimized schedule, and insights.

## Azure Deployment Mapping

| Component | Azure Service |
| --- | --- |
| API Hosting | Azure App Service or Azure Functions |
| AI Agents | Azure AI Foundry |
| Storage | Azure Blob Storage |
| Database | Azure SQL |
| Monitoring | Azure Monitor |
| Dashboard | Power BI |

## Future Enhancements

- OR-Tools no-overlap scheduling and resource balancing
- Emergency insertion and dynamic rescheduling
- No-show prediction and demand forecasting
- HL7, FHIR, EMR, RIS/PACS, and ERP integrations
