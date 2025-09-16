from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
import logging
from dotenv import load_dotenv

# Import our custom modules
from services.llm_service import LLMService
from services.superset_service import SupersetService
from services.data_service import DataService
from utils.file_handler import FileHandler

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
llm_service = LLMService()
superset_service = SupersetService()
data_service = DataService()
file_handler = FileHandler()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'services': {
            'llm': llm_service.is_healthy(),
            'superset': superset_service.is_healthy()
        }
    })

@app.route('/api/generate-dashboard', methods=['POST'])
def generate_dashboard():
    """Generate a new dashboard from requirements"""
    try:
        data = request.json
        requirements = data.get('requirements', '')
        uploaded_files = data.get('files', [])
        
        logger.info(f"Generating dashboard for requirements: {requirements[:100]}...")
        
        # Step 1: Process requirements with LLM
        logger.info("Step 1: Generating dashboard structure...")
        dashboard_structure = llm_service.generate_dashboard_structure(
            requirements, uploaded_files
        )
        
        # Step 2: Generate synthetic data
        logger.info("Step 2: Generating synthetic data...")
        synthetic_data = llm_service.generate_synthetic_data(
            dashboard_structure, uploaded_files
        )
        
        # Step 3: Create datasets in Superset (mock for now)
        logger.info("Step 3: Creating datasets...")
        dataset_ids = superset_service.create_datasets(synthetic_data)
        
        # Step 4: Create dashboard in Superset (mock for now)
        logger.info("Step 4: Creating dashboard...")
        dashboard_id = superset_service.create_dashboard(
            dashboard_structure, dataset_ids
        )
        
        return jsonify({
            'success': True,
            'dashboard_id': dashboard_id,
            'embed_url': f"{os.getenv('SUPERSET_BASE_URL')}/superset/dashboard/{dashboard_id}/?standalone=true",
            'config': dashboard_structure,
            'datasets': dataset_ids
        })
        
    except ValueError as e:
        # Handle LLM JSON parsing errors specifically
        logger.error(f"LLM parsing error: {str(e)}")
        return jsonify({
            'success': False,
            'error': f"LLM response error: {str(e)}"
        }), 400
    except Exception as e:
        logger.error(f"Error generating dashboard: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/refine-dashboard', methods=['POST'])
def refine_dashboard():
    """Refine an existing dashboard"""
    try:
        data = request.json
        dashboard_id = data.get('dashboard_id')
        refinement_request = data.get('request')
        current_config = data.get('current_config', {})
        
        logger.info(f"Refining dashboard {dashboard_id}: {refinement_request}")
        
        # Process refinement with LLM
        updated_config = llm_service.process_refinement(
            current_config, refinement_request
        )
        
        # Update Superset dashboard
        success = superset_service.update_dashboard(dashboard_id, updated_config)
        
        return jsonify({
            'success': success,
            'updated_config': updated_config,
            'dashboard_id': dashboard_id
        })
        
    except Exception as e:
        logger.error(f"Error refining dashboard: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export-dashboard/<int:dashboard_id>', methods=['GET'])
def export_dashboard(dashboard_id):
    """Export dashboard configuration and data"""
    try:
        # Get dashboard configuration from Superset
        dashboard_export = superset_service.export_dashboard(dashboard_id)
        
        # Get associated data files
        data_files = data_service.get_dashboard_data(dashboard_id)
        
        export_package = {
            'dashboard_json': dashboard_export,
            'data_files': data_files,
            'export_timestamp': pd.Timestamp.now().isoformat()
        }
        
        return jsonify(export_package)
        
    except Exception as e:
        logger.error(f"Error exporting dashboard: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/upload-files', methods=['POST'])
def upload_files():
    """Handle file uploads"""
    try:
        files = request.files.getlist('files')
        processed_files = []
        
        for file in files:
            if file.filename:
                processed_file = file_handler.process_upload(file)
                processed_files.append(processed_file)
        
        return jsonify({
            'success': True,
            'files': processed_files
        })
        
    except Exception as e:
        logger.error(f"Error uploading files: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true',
        host='0.0.0.0',
        port=5000
    )