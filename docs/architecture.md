

# IncidentMind AI – System Architecture

```mermaid
flowchart TD
    A[Engineer / User] --> B[Frontend Dashboard]
    B --> C[FastAPI Backend]

    C --> D[Log Processing]
    D --> E[Groq AI Engine]

    C --> F[Hindsight Memory]
    F --> G[Historical Incident Recall]
    G --> E

    E --> H[Root Cause Analysis]
    H --> I[Severity Classification]
    H --> J[Recovery Recommendations]
    H --> K[Preventive Actions]

    I --> L[Dashboard Results]
    J --> L
    K --> L

    L --> M[Engineer Feedback]
    M --> F

    F --> N[Future Incident Learning]
    N --> G
```
