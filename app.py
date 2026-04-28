import streamlit as st
from datetime import datetime, timedelta
import pandas as pd
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from database.db import Database
from mcp_tools.add_expense import AddExpenseTool
from mcp_tools.summary_tool import SummaryTool
from mcp_tools.analysis_tool import AnalysisTool
from mcp_tools.savings_tool import SavingsSuggestionTool
from mcp_tools.rag_tool import RAGQueryTool
from mcp_tools.visualization_tool import VisualizationTool
from agents.categorization_agent import CategorizationAgent
from agents.analysis_agent import AnalysisAgent
from agents.savings_agent import SavingsAgent
from agents.budget_agent import BudgetAgent
from utils.helpers import Helpers

# Page config
st.set_page_config(
    page_title="AI Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Initialize components
@st.cache_resource
def init_components():
    return {
        'db': Database(),
        'add_tool': AddExpenseTool(),
        'summary_tool': SummaryTool(),
        'analysis_tool': AnalysisTool(),
        'savings_tool': SavingsSuggestionTool(),
        'rag_tool': RAGQueryTool(),
        'viz_tool': VisualizationTool(),
        'cat_agent': CategorizationAgent(),
        'analysis_agent': AnalysisAgent(),
        'savings_agent': SavingsAgent(),
        'budget_agent': BudgetAgent(),
        'helpers': Helpers()
    }

components = init_components()

# Sidebar navigation
st.sidebar.title("💰 AI Expense Tracker")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Expense", "Expense History", "AI Insights", "RAG Chat Assistant", "Analytics"]
)

# Dashboard Page
if page == "Dashboard":
    st.title("📊 Dashboard")
    
    # Get summary
    summary = components['summary_tool'].execute("month")
    
    if summary['status'] == 'success':
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Spending", f"${summary['total_spending']:,.2f}")
        with col2:
            st.metric("Expenses", summary['expense_count'])
        with col3:
            avg = summary['statistics'].get('average', 0)
            st.metric("Average", f"${avg:,.2f}")
        with col4:
            max_exp = summary['statistics'].get('max', 0)
            st.metric("Highest", f"${max_exp:,.2f}")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Category Distribution")
            viz_result = components['viz_tool'].execute("category_pie", "month")
            if viz_result['chart']:
                st.pyplot(viz_result['chart'])
        
        with col2:
            st.subheader("Category Spending")
            viz_result = components['viz_tool'].execute("category_bar", "month")
            if viz_result['chart']:
                st.pyplot(viz_result['chart'])
        
        # Budget alerts
        st.subheader("💡 Budget Alerts")
        budget_check = components['budget_agent'].check_budget()
        if budget_check['alerts']:
            for alert in budget_check['alerts']:
                status = alert.get('status', 'warning')
                if status == 'exceeded':
                    st.error(f"⚠️ {alert['category']}: ${alert['spent']:.2f} / ${alert['limit']:.2f} ({alert['percentage']:.1f}%)")
                else:
                    st.warning(f"⚡ {alert['category']}: ${alert['spent']:.2f} / ${alert['limit']:.2f} ({alert['percentage']:.1f}%)")
        else:
            st.success("✅ All categories within budget!")

# Add Expense Page
elif page == "Add Expense":
    st.title("➕ Add Expense")
    
    with st.form("add_expense_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            amount = st.number_input("Amount ($)", min_value=0.01, step=0.01)
            description = st.text_input("Description")
            date = st.date_input("Date", datetime.now())
        
        with col2:
            category = st.selectbox(
                "Category",
                ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health", "Education", "Others"]
            )
            payment_method = st.selectbox(
                "Payment Method",
                ["Cash", "Credit Card", "Debit Card", "UPI", "Net Banking"]
            )
            auto_categorize = st.checkbox("Auto-categorize from description")
        
        submitted = st.form_submit_button("Add Expense")
        
        if submitted:
            # Auto-categorize if requested
            if auto_categorize and description:
                cat_result = components['cat_agent'].categorize(description, amount)
                if cat_result['status'] == 'success':
                    category = cat_result['category']
                    st.info(f"Auto-categorized as: {category}")
            
            # Add expense
            result = components['add_tool'].execute(
                amount=amount,
                category=category,
                description=description,
                date=date.strftime("%Y-%m-%d"),
                payment_method=payment_method
            )
            
            if result['status'] == 'success':
                st.success(f"✅ {result['message']}")
                # Rebuild RAG index
                components['rag_tool'].rebuild_index()
            else:
                st.error(f"❌ {result['message']}")

# Expense History Page
elif page == "Expense History":
    st.title("📜 Expense History")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_category = st.selectbox("Filter by Category", ["All"] + ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health", "Education", "Others"])
    with col2:
        filter_payment = st.selectbox("Filter by Payment", ["All", "Cash", "Credit Card", "Debit Card", "UPI", "Net Banking"])
    with col3:
        period = st.selectbox("Period", ["week", "month", "quarter", "year"])
    
    # Get expenses
    start_date, end_date = components['helpers'].get_date_range(period)
    expenses = components['db'].get_expenses_by_date_range(start_date, end_date)
    
    # Apply filters
    if filter_category != "All":
        expenses = [e for e in expenses if e['category'] == filter_category]
    if filter_payment != "All":
        expenses = [e for e in expenses if e.get('payment_method') == filter_payment]
    
    if expenses:
        df = pd.DataFrame(expenses)
        df = df[['date', 'amount', 'category', 'description', 'payment_method']]
        df = df.sort_values('date', ascending=False)
        
        st.dataframe(df, use_container_width=True)
        
        # Export option
        if st.button("📥 Export to CSV"):
            csv_file = "expenses_export.csv"
            components['helpers'].export_to_csv(expenses, csv_file)
            st.success(f"Exported to {csv_file}")
    else:
        st.info("No expenses found for the selected filters.")

# AI Insights Page  
elif page == "AI Insights":
    st.title("🤖 AI Insights")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Spending Analysis", "Savings Tips", "Anomaly Detection", "Monthly Report"])
    
    with tab1:
        st.subheader("Spending Analysis")
        if st.button("Generate Analysis"):
            with st.spinner("Analyzing..."):
                result = components['analysis_agent'].analyze_trends("month")
                if result['status'] == 'success':
                    st.write(result['analysis'])
    
    with tab2:
        st.subheader("Savings Suggestions")
        category_filter = st.selectbox("Category", ["All"] + ["Food", "Travel", "Shopping", "Bills", "Entertainment", "Health", "Education", "Others"])
        
        if st.button("Get Savings Tips"):
            with st.spinner("Generating tips..."):
                cat = None if category_filter == "All" else category_filter
                result = components['savings_tool'].execute("month", cat)
                if result['status'] == 'success':
                    st.write(result['suggestions'])
    
    with tab3:
        st.subheader("Unusual Expenses")
        if st.button("Detect Anomalies"):
            with st.spinner("Detecting..."):
                result = components['analysis_tool'].execute("month")
                if result['status'] == 'success' and result['unusual_expenses']:
                    for exp in result['unusual_expenses']:
                        st.warning(f"${exp['amount']:.2f} - {exp['category']} - {exp['description']} ({exp['reason']})")
                else:
                    st.success("No unusual expenses detected!")
    
    with tab4:
        st.subheader("Monthly Report")
        if st.button("Generate Report"):
            with st.spinner("Generating report..."):
                from utils.llm import LLMClient
                llm = LLMClient()
                expenses = components['db'].get_expenses_by_date_range(*components['helpers'].get_date_range("month"))
                report = llm.generate_monthly_report(expenses, datetime.now().strftime("%B %Y"))
                st.write(report)

# RAG Chat Assistant Page
elif page == "RAG Chat Assistant":
    st.title("💬 RAG Chat Assistant")
    st.write("Ask questions about your expenses!")
    
    # Chat interface
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about your expenses..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        # Get RAG response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = components['rag_tool'].execute(prompt, k=5)
                if result['status'] == 'success':
                    st.write(result['answer'])
                    
                    # Show sources
                    if result['sources']:
                        with st.expander("📚 Sources"):
                            for i, source in enumerate(result['sources'][:3], 1):
                                st.write(f"{i}. ${source['amount']} - {source['category']} - {source['description']}")
                    
                    st.session_state.messages.append({"role": "assistant", "content": result['answer']})
                else:
                    st.error(result['message'])

# Analytics Page
elif page == "Analytics":
    st.title("📈 Analytics")
    
    period = st.selectbox("Select Period", ["week", "month", "quarter", "year"])
    
    # Get data
    start_date, end_date = components['helpers'].get_date_range(period)
    expenses = components['db'].get_expenses_by_date_range(start_date, end_date)
    
    if expenses:
        # Monthly trend
        st.subheader("Monthly Spending Trend")
        viz_result = components['viz_tool'].execute("monthly_trend", "year")
        if viz_result['chart']:
            st.pyplot(viz_result['chart'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Payment Methods")
            viz_result = components['viz_tool'].execute("payment_method", period)
            if viz_result['chart']:
                st.pyplot(viz_result['chart'])
        
        with col2:
            st.subheader("Daily Spending")
            viz_result = components['viz_tool'].execute("daily_spending", period)
            if viz_result['chart']:
                st.pyplot(viz_result['chart'])
        
        # Budget summary
        st.subheader("Budget Overview")
        budget_summary = components['budget_agent'].get_budget_summary()
        if budget_summary['status'] == 'success':
            df = pd.DataFrame(budget_summary['summary'])
            st.dataframe(df, use_container_width=True)
    else:
        st.info("No data available for analytics.")

# Footer
st.sidebar.markdown("---")
st.sidebar.info("🚀 Powered by NVIDIA Llama 3.1 70B")
