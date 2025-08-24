#!/usr/bin/env python3
"""
Flask API Server for Anomaly Analyzer UI
Provides REST API endpoints for the React frontend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
import json
import subprocess
from datetime import datetime

# Add the parent directory to the path to import our anomaly analyzer
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from src.core.query_processor import QueryProcessor
    from src.core.metadata_manager import MetadataManager
    from src.analyzers.generalized_analyzer import GeneralizedAnalyzer
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running from the ui/ directory and the anomaly analyzer is set up")
    sys.exit(1)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize our anomaly analyzer components
metadata_manager = MetadataManager()
analyzer = GeneralizedAnalyzer(metadata_manager)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Anomaly Analyzer API'
    })

@app.route('/api/query', methods=['POST'])
def process_query():
    """Process a query and return results"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        # Process the query using our existing system
        query_processor = QueryProcessor(metadata_manager)
        query_info = query_processor.process_query(query)
        
        if not query_info:
            return jsonify({'error': 'Could not process query'}), 400
        
        # Get analysis results
        if query_info['query_type'] == 'ROOT_CAUSE':
            results = analyzer.analyze_root_causes(
                query_info['target_kpi'],
                query_info['target_level'],
                query_info['target_value']
            )
        elif query_info['query_type'] == 'ANOMALY_CHECK':
            results = analyzer.check_anomaly(
                query_info['target_kpi'],
                query_info['target_level'],
                query_info['target_value']
            )
        elif query_info['query_type'] == 'INFO_RETRIEVAL':
            results = analyzer.get_information(
                query_info['target_kpi'],
                query_info['target_level'],
                query_info['target_value']
            )
        else:
            results = {'message': 'Query type not supported'}
        
        return jsonify({
            'success': True,
            'query_info': query_info,
            'results': results,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/graph', methods=['GET'])
def get_graph_data():
    """Get the current graph data for visualization"""
    try:
        # Load the graph data
        graph_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'generalized_graph.json')
        
        if not os.path.exists(graph_path):
            return jsonify({'error': 'Graph data not found'}), 404
        
        with open(graph_path, 'r') as f:
            graph_data = json.load(f)
        
        return jsonify({
            'success': True,
            'graph': graph_data,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/metadata', methods=['GET'])
def get_metadata():
    """Get system metadata"""
    try:
        metadata = metadata_manager.metadata
        
        return jsonify({
            'success': True,
            'metadata': {
                'dimension_sets': metadata.dimension_sets,
                'kpis': metadata.kpis,
                'causal_relationships': metadata.causal_relationships,
                'hybrid_hierarchies': metadata.hybrid_hierarchies
            },
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/suggestions', methods=['GET'])
def get_query_suggestions():
    """Get query suggestions"""
    suggestions = [
        "Why is revenue declining for Berlin?",
        "What caused the anomaly in customer count for Munich?",
        "Why is AOV anomalous for Paris?",
        "Analyze performance issues with ARPU for Nuremberg",
        "What's wrong with orders for Marseille?",
        "Show me graph statistics",
        "Check if revenue is anomalous for Berlin",
        "Get information about customers in Munich",
        "Why is revenue declining for Germany?",
        "Why is revenue declining for Smartphone?",
        "Why is revenue declining for Bavaria*Galaxy?",
        "What is revenue of Germany?"
    ]
    
    return jsonify({
        'success': True,
        'suggestions': suggestions,
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting Anomaly Analyzer API Server...")
    print("📡 API will be available at: http://localhost:5000")
    print("🌐 UI will be available at: http://localhost:5173")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
