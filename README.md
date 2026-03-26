# Dodge-SAP: Intelligent OTC Data Mapper

An AI-powered visualization and analysis tool for SAP Order-to-Cash (OTC) datasets. This application aggregates data from multiple distributed JSON modules to provide a unified Knowledge Graph and natural language chat interface.

## 🚀 Features
- **Distributed Data Ingestion**: Automatically scans 19+ subdirectories for SAP JSON exports.
- **Interactive Knowledge Graph**: Visualizes relationships between Accounting Documents and Customers using `Vis.js`.
- **AI-Powered Chat**: Query specific SAP Document IDs and get instant tabular and descriptive results.
- **Floating Metadata Cards**: Click any node in the graph to see full SAP field details.

## 📂 Project Structure
- `src/app.py`: Main Streamlit application logic.
- `datasets/sap-data.json/`: Repository containing 19 folders of SAP module data.
- `requirements.txt`: Python dependencies.

## 🛠️ Installation & Setup
1. **Clone the repository**:
   ```bash
   git clone <your-repo-link>
   cd Dodge-ai-task