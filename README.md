# Enterprise GenAI-LIMS

### AI-Powered Laboratory Information Management System

An educational portfolio project demonstrating how SQL Server, Python, Streamlit, and Generative AI can support diagnostic laboratory operations, data analytics, and SOP information retrieval.

## Project Overview

Enterprise GenAI-LIMS is a prototype Laboratory Information Management System designed around common diagnostic laboratory workflows.

It aims to bring laboratory operational data, analytics, and AI-assisted information retrieval into one application.

The project uses synthetic data and is intended for learning and demonstration purposes.

## Technology Stack

- **Database:** Microsoft SQL Server
- **Programming:** Python
- **Frontend:** Streamlit
- **Data Analysis:** Pandas
- **Visualization:** Plotly
- **Generative AI:** Ollama, Llama 3.2
- **RAG:** ChromaDB, Nomic Embeddings
- **Database Connectivity:** PyODBC

## Key Features

### Laboratory Operations

- Sample and test tracking
- Laboratory workflow monitoring
- Branch and department analytics

### Data Analytics

- Sample volume analysis
- Turnaround time monitoring
- Quality control monitoring
- Sample rejection analysis
- Equipment maintenance reporting

### Generative AI Assistant

- AI-assisted laboratory operational summaries
- Natural-language questions about laboratory information

### RAG-Based SOP Assistant

- Search indexed laboratory SOP documents
- Retrieve relevant document sections
- Generate answers grounded in retrieved context
- Display source information where available

### Security Features

- User authentication
- Role-based interface permissions
- Password hashing
- Audit activity logging

*List only features that are implemented and tested in your current version.*

## Project Architecture

Laboratory Users
↓
Streamlit Application
↓
Authentication and Role Management
↓
Python Application Layer
↓
SQL Server Database
↓
Analytics and Reporting

The AI components connect to the local language model and the SOP retrieval pipeline.

## Project Structure

```text
Enterprise-GenAI-LIMS/
│
├── app.py
├── modules/
├── documents/
├── models/
├── tests/
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

1. Clone the repository.
2. Install the required Python packages.
3. Configure your SQL Server connection.
4. Configure Ollama and download the required language and embedding models.
5. Start the Streamlit application.

Example:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Additional database setup and model instructions will be documented as the project is finalized.

## Important Limitations

- This is a synthetic-data portfolio prototype.
- It is not a validated or production-ready LIMS.
- AI-generated information requires human verification.
- The application must not be used to diagnose patients or authorize laboratory results.
- Real patient data and confidential laboratory information must not be uploaded to this public repository.

## Future Enhancements

- Advanced laboratory analytics
- Improved data quality monitoring
- More comprehensive automated testing
- Stronger production-grade security
- Improved AI response validation and source traceability

## Author

B.Sc. Medical Laboratory Technology graduate interested in healthcare data analytics, clinical data management, laboratory information systems, and healthcare AI.
