from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import sys
import os
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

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
from utils.llm import LLMClient
import io
import base64

app = Flask(__name__)
CORS(app)

# Initialize components
db = Database()
add_tool = AddExpenseTool()
summary_tool = SummaryTool()
analysis_tool = AnalysisTool()
savings_tool = SavingsSuggestionTool()
rag_tool = RAGQueryTool()
viz_tool = VisualizationTool()
cat_agent = CategorizationAgent()
analysis_agent = AnalysisAgent()
savings_agent = SavingsAgent()
budget_agent = BudgetAgent()
helpers = Helpers()
llm_client = LLMClient()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard data"""
    try:
        summary = summary_tool.execute("month")
        budget_check = budget_agent.check_budget()
        
        return jsonify({
            'status': 'success',
            'data': {
                'summary': summary,
                'budget_alerts': budget_check.get('alerts', [])
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses with filters"""
    try:
        period = request.args.get('period', 'month')
        category = request.args.get('category', None)
        payment_method = request.args.get('payment_method', None)
        
        start_date, end_date = helpers.get_date_range(period)
        expenses = db.get_expenses_by_date_range(start_date, end_date)
        
        # Apply filters
        if category and category != 'All':
            expenses = [e for e in expenses if e['category'] == category]
        if payment_method and payment_method != 'All':
            expenses = [e for e in expenses if e.get('payment_method') == payment_method]
        
        return jsonify({
            'status': 'success',
            'data': expenses
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add new expense"""
    try:
        data = request.json
        
        # Auto-categorize if requested
        category = data['category']
        if data.get('auto_categorize') and data.get('description'):
            cat_result = cat_agent.categorize(data['description'], data['amount'])
            if cat_result['status'] == 'success':
                category = cat_result['category']
        
        result = add_tool.execute(
            amount=float(data['amount']),
            category=category,
            description=data['description'],
            date=data['date'],
            payment_method=data['payment_method']
        )
        
        if result['status'] == 'success':
            # Rebuild RAG index
            rag_tool.rebuild_index()
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete expense"""
    try:
        db.delete_expense(expense_id)
        rag_tool.rebuild_index()
        return jsonify({'status': 'success', 'message': 'Expense deleted'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/analysis', methods=['GET'])
def get_analysis():
    """Get spending analysis"""
    try:
        period = request.args.get('period', 'month')
        result = analysis_tool.execute(period)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/savings-tips', methods=['GET'])
def get_savings_tips():
    """Get savings suggestions"""
    try:
        period = request.args.get('period', 'month')
        category = request.args.get('category', None)
        result = savings_tool.execute(period, category)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/rag/query', methods=['POST'])
def rag_query():
    """RAG chat query"""
    try:
        data = request.json
        question = data.get('question', '')
        result = rag_tool.execute(question, k=5)
        return jsonify(result)
    except Exception as e:
        print(f"RAG error: {str(e)}")  # Debug logging
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/chart/<chart_type>', methods=['GET'])
def get_chart(chart_type):
    """Get chart data"""
    try:
        period = request.args.get('period', 'month')
        result = viz_tool.execute(chart_type, period)
        
        if result['status'] == 'success' and result['chart']:
            # Convert matplotlib figure to base64
            buf = io.BytesIO()
            result['chart'].savefig(buf, format='png', bbox_inches='tight', dpi=100)
            plt.close(result['chart'])  # Close figure to free memory
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            buf.close()
            
            return jsonify({
                'status': 'success',
                'image': f'data:image/png;base64,{img_base64}'
            })
        else:
            return jsonify(result)
    except Exception as e:
        print(f"Chart error: {str(e)}")  # Debug logging
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/insights/analysis', methods=['GET'])
def get_trend_analysis():
    """Get AI trend analysis"""
    try:
        period = request.args.get('period', 'month')
        result = analysis_agent.analyze_trends(period)
        return jsonify(result)
    except Exception as e:
        print(f"Analysis error: {str(e)}")  # Debug logging
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/insights/anomalies', methods=['GET'])
def get_anomalies():
    """Detect anomalies"""
    try:
        period = request.args.get('period', 'month')
        result = analysis_agent.detect_anomalies(period)
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/insights/report', methods=['GET'])
def get_monthly_report():
    """Generate monthly report"""
    try:
        start_date, end_date = helpers.get_date_range("month")
        expenses = db.get_expenses_by_date_range(start_date, end_date)
        report = llm_client.generate_monthly_report(expenses, datetime.now().strftime("%B %Y"))
        
        return jsonify({
            'status': 'success',
            'report': report
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/budget/summary', methods=['GET'])
def get_budget_summary():
    """Get budget summary"""
    try:
        result = budget_agent.get_budget_summary()
        return jsonify(result)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    """Export expenses to CSV"""
    try:
        period = request.args.get('period', 'month')
        start_date, end_date = helpers.get_date_range(period)
        expenses = db.get_expenses_by_date_range(start_date, end_date)
        
        csv_file = 'data/expenses_export.csv'
        helpers.export_to_csv(expenses, csv_file)
        
        return send_file(csv_file, as_attachment=True, download_name='expenses.csv')
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
