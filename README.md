# 💰 AI-Powered Expense Tracker with MCP & RAG

A complete AI-powered expense tracking system featuring Model Context Protocol (MCP) architecture, Retrieval-Augmented Generation (RAG), and multi-agent intelligence powered by NVIDIA's Llama 3.1 70B Instruct model.

## 🌟 Features

### Core Functionality
- **Expense Management**: Add, edit, delete, and track daily expenses
- **Smart Categorization**: AI-powered automatic expense categorization
- **Multi-Category Support**: Food, Travel, Shopping, Bills, Entertainment, Health, Education, Others
- **Payment Tracking**: Track expenses by payment method (Cash, Credit Card, Debit Card, UPI, Net Banking)

### AI-Powered Features
- **RAG Chat Assistant**: Ask natural language questions about your expenses
- **Spending Analysis**: AI-driven insights into spending patterns
- **Savings Suggestions**: Personalized tips to reduce expenses
- **Anomaly Detection**: Identify unusual or suspicious transactions
- **Budget Alerts**: Real-time notifications when approaching budget limits
- **Monthly Reports**: Comprehensive AI-generated financial reports

### Visualizations
- Category-wise pie charts
- Monthly spending trends
- Payment method distribution
- Daily spending patterns
- Category comparison bar charts

### MCP Architecture
Six specialized MCP tools:
1. **add_expense_tool**: Add expenses to database
2. **get_expense_summary_tool**: Generate spending summaries
3. **monthly_analysis_tool**: Analyze spending patterns
4. **savings_suggestion_tool**: Generate savings tips
5. **rag_query_tool**: Answer questions using RAG
6. **visualization_tool**: Create charts and graphs

### Multi-Agent System
Four intelligent agents:
1. **Categorization Agent**: Auto-categorize expenses
2. **Analysis Agent**: Analyze trends and patterns
3. **Savings Agent**: Provide financial advice
4. **Budget Agent**: Monitor budgets and send alerts

## 🏗️ Architecture

```
expense-tracker-mcp/
│
├── app.py                      # Streamlit frontend
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── .env.example               # Example env file
├── .gitignore                 # Git ignore rules
│
├── database/
│   ├── db.py                  # Database manager
│   └── schema.sql             # Database schema
│
├── mcp_tools/
│   ├── add_expense.py         # Add expense tool
│   ├── summary_tool.py        # Summary generation
│   ├── analysis_tool.py       # Spending analysis
│   ├── savings_tool.py        # Savings suggestions
│   ├── rag_tool.py            # RAG query tool
│   └── visualization_tool.py  # Chart generation
│
├── agents/
│   ├── categorization_agent.py # Auto-categorization
│   ├── analysis_agent.py       # Trend analysis
│   ├── savings_agent.py        # Savings advice
│   └── budget_agent.py         # Budget monitoring
│
├── rag/
│   ├── embedding.py           # Embedding generation
│   ├── vector_store.py        # FAISS vector store
│   ├── retriever.py           # Document retrieval
│   └── rag_pipeline.py        # Complete RAG pipeline
│
├── utils/
│   ├── llm.py                 # LLM client (Llama 3.1 70B)
│   ├── charts.py              # Chart generation
│   └── helpers.py             # Utility functions
│
└── data/
    └── expenses.csv           # CSV export location
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- NVIDIA API key for Llama 3.1 70B access

### Step 1: Clone or Download
```bash
cd expense-tracker-mcp
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
Create a `.env` file in the project root:
```bash
NVIDIA_API_KEY=your_nvidia_api_key_here
```

Get your NVIDIA API key from: https://build.nvidia.com/

### Step 4: Initialize Database
The database will be automatically initialized on first run.

## 🎯 Usage

### Start the Application
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Navigation

#### 1. Dashboard
- View total spending, expense count, and statistics
- See category distribution pie chart
- Monitor budget alerts
- Quick overview of financial health

#### 2. Add Expense
- Enter amount, description, and date
- Select category and payment method
- Enable auto-categorization for AI-powered category suggestions
- Instant expense recording

#### 3. Expense History
- View all expenses in a table
- Filter by category, payment method, and time period
- Export to CSV for external analysis
- Sort and search functionality

#### 4. AI Insights
- **Spending Analysis**: Get AI-powered analysis of spending patterns
- **Savings Tips**: Receive personalized savings suggestions
- **Anomaly Detection**: Identify unusual expenses
- **Monthly Report**: Generate comprehensive financial reports

#### 5. RAG Chat Assistant
- Ask natural language questions about your expenses
- Examples:
  - "Where did I spend the most money?"
  - "How can I reduce food expenses?"
  - "Show unusual spending patterns"
  - "What is my monthly average expense?"
- View source expenses for each answer

#### 6. Analytics
- Monthly spending trends
- Payment method distribution
- Daily spending patterns
- Budget overview and tracking

## 🤖 MCP Tools Usage

### Add Expense Tool
```python
from mcp_tools.add_expense import AddExpenseTool

tool = AddExpenseTool()
result = tool.execute(
    amount=50.00,
    category="Food",
    description="Lunch at restaurant",
    date="2024-04-29",
    payment_method="Credit Card"
)
```

### Summary Tool
```python
from mcp_tools.summary_tool import SummaryTool

tool = SummaryTool()
result = tool.execute(period="month")
# Returns total spending, category breakdown, statistics
```

### Analysis Tool
```python
from mcp_tools.analysis_tool import AnalysisTool

tool = AnalysisTool()
result = tool.execute(period="month")
# Returns highest spending category, unusual expenses, trends
```

### Savings Tool
```python
from mcp_tools.savings_tool import SavingsSuggestionTool

tool = SavingsSuggestionTool()
result = tool.execute(period="month", category="Food")
# Returns AI-generated savings suggestions
```

### RAG Query Tool
```python
from mcp_tools.rag_tool import RAGQueryTool

tool = RAGQueryTool()
result = tool.execute(
    question="What are my highest expenses?",
    k=5
)
# Returns answer with relevant expense sources
```

### Visualization Tool
```python
from mcp_tools.visualization_tool import VisualizationTool

tool = VisualizationTool()
result = tool.execute(
    chart_type="category_pie",
    period="month"
)
# Returns matplotlib figure
```

## 🧠 RAG System Workflow

1. **Indexing**: Expenses are converted to embeddings using SentenceTransformer (all-MiniLM-L6-v2)
2. **Storage**: Embeddings stored in FAISS vector database for fast similarity search
3. **Retrieval**: User questions are embedded and matched against expense embeddings
4. **Generation**: Retrieved expenses are sent to Llama 3.1 70B for answer generation
5. **Response**: Contextual answer with source expenses returned to user

## 🤖 AI Agents

### Categorization Agent
Automatically categorizes expenses based on description using LLM inference.

### Analysis Agent
- Analyzes spending trends
- Detects anomalies
- Compares periods
- Generates insights

### Savings Agent
- Identifies savings opportunities
- Generates personalized advice
- Calculates potential savings

### Budget Agent
- Monitors budget limits
- Sends alerts at 80% threshold
- Tracks spending by category
- Provides budget summaries

## 🔧 Configuration

### Budget Limits
Default budget limits (monthly):
- Food: $500
- Travel: $300
- Shopping: $400
- Bills: $600
- Entertainment: $200
- Health: $300
- Education: $400
- Others: $200

Modify in `agents/budget_agent.py`

### LLM Parameters
Configure in `utils/llm.py`:
- Temperature: 0.2 (default)
- Top P: 0.7
- Max Tokens: 1024
- Model: meta/llama-3.1-70b-instruct

### RAG Settings
Configure in `rag/embedding.py`:
- Model: all-MiniLM-L6-v2
- Embedding dimension: 384
- Retrieval count (k): 5

## 📊 Database Schema

### expenses
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- amount (REAL)
- category (TEXT)
- description (TEXT)
- date (DATE)
- payment_method (TEXT)
- created_at (TIMESTAMP)

### ai_insights
- id (PRIMARY KEY)
- user_id (FOREIGN KEY)
- insight_type (TEXT)
- insight_text (TEXT)
- created_at (TIMESTAMP)

### users
- id (PRIMARY KEY)
- username (TEXT)
- email (TEXT)
- created_at (TIMESTAMP)

## 🔒 Security

- API keys stored in `.env` file (not committed to git)
- Parameterized SQL queries prevent injection
- Input validation on all user inputs
- No sensitive data in logs

## 🐛 Troubleshooting

### NVIDIA API Key Error
Ensure your `.env` file contains a valid NVIDIA API key:
```
NVIDIA_API_KEY=nvapi-xxxxxxxxxxxxx
```

### Database Not Found
The database is created automatically. If issues persist, delete `expense_tracker.db` and restart.

### FAISS Index Error
Delete `expense_index.faiss` and `expense_index_metadata.pkl` to rebuild the index.

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## 📈 Future Enhancements

- Multi-user support with authentication
- Recurring expense tracking
- Receipt image upload and OCR
- Mobile app integration
- Bank account synchronization
- Advanced forecasting models
- Custom budget categories
- Expense sharing and splitting

## 🤝 Contributing

This is a complete production-ready system. Feel free to extend and customize based on your needs.

## 📝 License

MIT License - Free to use and modify

## 🙏 Acknowledgments

- **NVIDIA** for Llama 3.1 70B API access
- **Streamlit** for the amazing web framework
- **FAISS** for efficient vector search
- **Sentence Transformers** for embeddings

## 📧 Support

For issues or questions, please check the troubleshooting section or review the code documentation.

---

**Built with ❤️ using NVIDIA Llama 3.1 70B, Streamlit, and Python**
