# AI-Powered Random Test Data Generator

A professional-grade web application to generate realistic test data from Oracle SQL schemas using Faker and DeepSeek AI.

## Features
- **Modern Banking UI**: Sleek, enterprise-grade dashboard.
- **AI-Powered**: Uses DeepSeek API for realistic banking narratives, remarks, and decision texts.
- **Referential Integrity**: Maintains linked IDs (like ACCOUNTID, CIF) across multiple tables.
- **Excel-Driven**: Upload schemas in Excel format using `~` separated values.
- **Multi-Sheet Output**: Generates separate sheets for each table with auto-formatted columns.

## Tech Stack
- **Frontend**: HTML5, Vanilla CSS3, JavaScript.
- **Backend**: Python 3.10+, FastAPI.
- **AI**: DeepSeek API.
- **Libraries**: pandas, faker, openpyxl, xlsxwriter, openai.

## Setup Instructions

### 1. Clone/Extract the Project
Ensure you have the project structure ready.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Create a `.env` file in the root directory (use `.env.example` as a template):
```env
DEEPSEEK_API_KEY=your_actual_key_here
```

### 4. Run the Application
```bash
python main.py
```
Or use uvicorn directly:
```bash
uvicorn main:app --reload --port 8000
```

### 5. Access the Web App
Open your browser and navigate to: `http://localhost:8000`

## Usage Guide
1. **Prepare Schema**: Create an Excel file where rows are formatted as `TABLE_NAME ~ COLUMN_NAME ~ DATATYPE`.
2. **Upload**: Drag and drop the Excel file into the dashboard.
3. **Select Records**: Choose how many records you want to generate (up to 10,000).
4. **Generate**: Click "Generate Test Data".
5. **Download**: Once complete, click the download button to get your data in Excel format.

## Troubleshooting
- **AI Text not generating**: Ensure your `DEEPSEEK_API_KEY` is valid and has credits.
- **Schema Parsing Error**: Check if your Excel rows correctly use the `~` separator.
