"""
Flask Backend API for Healthcare Anomaly Detection System
Provides REST APIs for anomaly logs, patient history, and real-time monitoring
"""

from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from database_config import get_db_connection
from datetime import datetime, timedelta
import psycopg2.extras

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# ==================== API ENDPOINTS ====================

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/anomalies', methods=['GET'])
def get_anomalies():
    """
    Fetch all anomaly logs
    Query params:
        - limit: number of records (default: 1000)
        - severity: filter by severity (HIGH, MEDIUM, LOW)
        - patient_id: filter by patient ID
    """
    limit = request.args.get('limit', 1000, type=int)
    severity = request.args.get('severity', None)
    patient_id = request.args.get('patient_id', None)
    
    query = """
    SELECT 
        id, timestamp, patient_id, anomaly_score, severity,
        heart_rate as "heart_rate", 
        respiratory_rate,
        body_temperature as "temperature",
        oxygen_saturation as "spo2",
        systolic_bp, diastolic_bp,
        derived_hrv, derived_map,
        contributing_vitals, primary_contributor, contributor_percentage
    FROM anomaly_logs
    WHERE 1=1
    """
    
    params = []
    if severity:
        query += " AND severity = %s"
        params.append(severity)
    
    if patient_id:
        query += " AND patient_id = %s"
        params.append(patient_id)
    
    query += " ORDER BY timestamp DESC LIMIT %s"
    params.append(limit)
    
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query, params)
                anomalies = cursor.fetchall()
                
                # Convert to JSON-serializable format
                result = []
                for row in anomalies:
                    row_dict = dict(row)
                    if row_dict['timestamp']:
                        row_dict['timestamp'] = row_dict['timestamp'].isoformat()
                    result.append(row_dict)
                
                return jsonify({
                    'success': True,
                    'count': len(result),
                    'data': result
                })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/patients/<patient_id>/history', methods=['GET'])
def get_patient_history(patient_id):
    """Fetch anomaly history for a specific patient"""
    
    limit = request.args.get('limit', 100, type=int)
    
    query = """
    SELECT 
        id, timestamp, anomaly_score, severity,
        heart_rate, respiratory_rate, body_temperature as temperature,
        oxygen_saturation as spo2, systolic_bp, diastolic_bp,
        contributing_vitals, primary_contributor, contributor_percentage
    FROM anomaly_logs
    WHERE patient_id = %s
    ORDER BY timestamp DESC
    LIMIT %s
    """
    
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query, (patient_id, limit))
                history = cursor.fetchall()
                
                result = []
                for row in history:
                    row_dict = dict(row)
                    if row_dict['timestamp']:
                        row_dict['timestamp'] = row_dict['timestamp'].isoformat()
                    result.append(row_dict)
                
                return jsonify({
                    'success': True,
                    'patient_id': patient_id,
                    'count': len(result),
                    'data': result
                })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """Get dashboard statistics"""
    
    query = """
    SELECT 
        COUNT(DISTINCT patient_id) as active_patients,
        COUNT(*) as total_anomalies,
        SUM(CASE WHEN severity = 'HIGH' THEN 1 ELSE 0 END) as high_risk_count,
        SUM(CASE WHEN severity = 'MEDIUM' THEN 1 ELSE 0 END) as medium_risk_count,
        SUM(CASE WHEN severity = 'LOW' THEN 1 ELSE 0 END) as low_risk_count,
        AVG(anomaly_score) as avg_score,
        MAX(timestamp) as last_alert
    FROM anomaly_logs
    WHERE timestamp >= NOW() - INTERVAL '1 hour'
    """
    
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query)
                stats = cursor.fetchone()
                
                result = dict(stats)
                if result['last_alert']:
                    result['last_alert'] = result['last_alert'].isoformat()
                
                return jsonify({
                    'success': True,
                    'data': result
                })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/trends', methods=['GET'])
def get_trends():
    """Get trend data for charts"""
    
    hours = request.args.get('hours', 1, type=int)
    
    query = """
    SELECT 
        DATE_TRUNC('minute', timestamp) as time_bucket,
        AVG(anomaly_score) as avg_score,
        AVG(heart_rate) as avg_heart_rate,
        AVG(oxygen_saturation) as avg_spo2,
        AVG(body_temperature) as avg_temperature,
        AVG(systolic_bp) as avg_systolic,
        AVG(diastolic_bp) as avg_diastolic
    FROM anomaly_logs
    WHERE timestamp >= NOW() - INTERVAL '%s hours'
    GROUP BY time_bucket
    ORDER BY time_bucket DESC
    LIMIT 100
    """
    
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query, (hours,))
                trends = cursor.fetchall()
                
                result = []
                for row in trends:
                    row_dict = dict(row)
                    if row_dict['time_bucket']:
                        row_dict['time_bucket'] = row_dict['time_bucket'].isoformat()
                    result.append(row_dict)
                
                return jsonify({
                    'success': True,
                    'count': len(result),
                    'data': result
                })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/patients', methods=['GET'])
def get_patients():
    """Get list of all patients with their latest anomaly"""
    
    query = """
    SELECT DISTINCT ON (patient_id)
        patient_id,
        timestamp as last_seen,
        anomaly_score as last_score,
        severity as last_severity
    FROM anomaly_logs
    ORDER BY patient_id, timestamp DESC
    """
    
    try:
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query)
                patients = cursor.fetchall()
                
                result = []
                for row in patients:
                    row_dict = dict(row)
                    if row_dict['last_seen']:
                        row_dict['last_seen'] = row_dict['last_seen'].isoformat()
                    result.append(row_dict)
                
                return jsonify({
                    'success': True,
                    'count': len(result),
                    'data': result
                })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting Flask API Server...")
    print("📊 Dashboard: http://127.0.0.1:5000/")
    print("🔌 API: http://127.0.0.1:5000/api/anomalies")
    app.run(debug=True, host='0.0.0.0', port=5000)
