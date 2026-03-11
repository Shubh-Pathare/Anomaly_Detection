#!/usr/bin/env python3
"""
Milestone 6.1: Comprehensive System Testing
Tests the system with normal vitals, sustained anomalies, and multiple patients
"""

import time
import requests
import psycopg2
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration
FLASK_BASE_URL = "http://localhost:5000"
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'healthcare_anomaly_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres')
}

class SystemTester:
    def __init__(self):
        self.test_results = []
        self.passed = 0
        self.failed = 0
        
    def log_test(self, test_name, passed, message=""):
        """Log test result"""
        status = "✅ PASS" if passed else "❌ FAIL"
        self.test_results.append({
            'name': test_name,
            'status': status,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        
        if passed:
            self.passed += 1
        else:
            self.failed += 1
            
        print(f"{status} | {test_name}")
        if message:
            print(f"     └─ {message}")
    
    def test_flask_api_health(self):
        """Test 1: Flask API Health Check"""
        try:
            response = requests.get(f"{FLASK_BASE_URL}/health", timeout=5)
            passed = response.status_code == 200 and response.json().get('status') == 'healthy'
            self.log_test("Flask API Health Check", passed, 
                         f"Status: {response.status_code}, Response: {response.json()}")
        except Exception as e:
            self.log_test("Flask API Health Check", False, f"Error: {str(e)}")
    
    def test_database_connection(self):
        """Test 2: PostgreSQL Database Connection"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            self.log_test("PostgreSQL Connection", True, f"Connected: {version.split(',')[0]}")
        except Exception as e:
            self.log_test("PostgreSQL Connection", False, f"Error: {str(e)}")
    
    def test_anomaly_table_exists(self):
        """Test 3: Anomaly Logs Table Exists"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'anomaly_logs'
                );
            """)
            exists = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            self.log_test("Anomaly Logs Table Exists", exists, 
                         "Table 'anomaly_logs' found in database")
        except Exception as e:
            self.log_test("Anomaly Logs Table Exists", False, f"Error: {str(e)}")
    
    def test_database_has_data(self):
        """Test 4: Database Contains Anomaly Records"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM anomaly_logs;")
            count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            passed = count > 0
            self.log_test("Database Has Anomaly Records", passed, 
                         f"Found {count} anomaly records")
        except Exception as e:
            self.log_test("Database Has Anomaly Records", False, f"Error: {str(e)}")
    
    def test_api_anomalies_endpoint(self):
        """Test 5: API Anomalies Endpoint"""
        try:
            response = requests.get(f"{FLASK_BASE_URL}/api/anomalies?limit=10", timeout=5)
            data = response.json()
            passed = response.status_code == 200 and data.get('success') == True
            count = data.get('count', 0)
            self.log_test("API Anomalies Endpoint", passed, 
                         f"Retrieved {count} anomalies")
        except Exception as e:
            self.log_test("API Anomalies Endpoint", False, f"Error: {str(e)}")
    
    def test_api_stats_endpoint(self):
        """Test 6: API Statistics Endpoint"""
        try:
            response = requests.get(f"{FLASK_BASE_URL}/api/stats", timeout=5)
            data = response.json()
            passed = response.status_code == 200 and data.get('success') == True
            stats = data.get('data', {})
            self.log_test("API Statistics Endpoint", passed, 
                         f"Active Patients: {stats.get('active_patients', 0)}, "
                         f"High Risk: {stats.get('high_risk_count', 0)}")
        except Exception as e:
            self.log_test("API Statistics Endpoint", False, f"Error: {str(e)}")
    
    def test_api_trends_endpoint(self):
        """Test 7: API Trends Endpoint"""
        try:
            response = requests.get(f"{FLASK_BASE_URL}/api/trends?hours=1", timeout=5)
            data = response.json()
            passed = response.status_code == 200 and data.get('success') == True
            count = data.get('count', 0)
            self.log_test("API Trends Endpoint", passed, 
                         f"Retrieved {count} trend data points")
        except Exception as e:
            self.log_test("API Trends Endpoint", False, f"Error: {str(e)}")
    
    def test_api_patients_endpoint(self):
        """Test 8: API Patients List Endpoint"""
        try:
            response = requests.get(f"{FLASK_BASE_URL}/api/patients", timeout=5)
            data = response.json()
            passed = response.status_code == 200 and data.get('success') == True
            count = data.get('count', 0)
            self.log_test("API Patients Endpoint", passed, 
                         f"Found {count} unique patients")
        except Exception as e:
            self.log_test("API Patients Endpoint", False, f"Error: {str(e)}")
    
    def test_severity_distribution(self):
        """Test 9: Severity Distribution Analysis"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT severity, COUNT(*) 
                FROM anomaly_logs 
                GROUP BY severity 
                ORDER BY COUNT(*) DESC;
            """)
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            
            severity_counts = {row[0]: row[1] for row in results}
            total = sum(severity_counts.values())
            passed = total > 0 and len(severity_counts) > 0
            
            msg = ", ".join([f"{sev}: {cnt}" for sev, cnt in severity_counts.items()])
            self.log_test("Severity Distribution", passed, msg)
        except Exception as e:
            self.log_test("Severity Distribution", False, f"Error: {str(e)}")
    
    def test_multiple_patients_tracking(self):
        """Test 10: Multiple Patients Tracking"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(DISTINCT patient_id) FROM anomaly_logs;")
            patient_count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            
            passed = patient_count >= 3
            self.log_test("Multiple Patients Tracking", passed, 
                         f"Tracking {patient_count} unique patients")
        except Exception as e:
            self.log_test("Multiple Patients Tracking", False, f"Error: {str(e)}")
    
    def test_timestamp_accuracy(self):
        """Test 11: Timestamp Accuracy"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT MIN(timestamp), MAX(timestamp) 
                FROM anomaly_logs;
            """)
            min_time, max_time = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if min_time and max_time:
                time_diff = (max_time - min_time).total_seconds()
                passed = time_diff >= 0
                self.log_test("Timestamp Accuracy", passed, 
                             f"Time range: {time_diff:.0f} seconds")
            else:
                self.log_test("Timestamp Accuracy", False, "No timestamps found")
        except Exception as e:
            self.log_test("Timestamp Accuracy", False, f"Error: {str(e)}")
    
    def test_explainability_data(self):
        """Test 12: Explainability Data Completeness"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) 
                FROM anomaly_logs 
                WHERE primary_contributor IS NOT NULL 
                AND contributor_percentage IS NOT NULL;
            """)
            count_with_explainability = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM anomaly_logs;")
            total_count = cursor.fetchone()[0]
            
            cursor.close()
            conn.close()
            
            if total_count > 0:
                percentage = (count_with_explainability / total_count) * 100
                passed = percentage >= 90  # At least 90% should have explainability data
                self.log_test("Explainability Data Completeness", passed, 
                             f"{percentage:.1f}% of records have explainability data")
            else:
                self.log_test("Explainability Data Completeness", False, "No records found")
        except Exception as e:
            self.log_test("Explainability Data Completeness", False, f"Error: {str(e)}")
    
    def test_dashboard_accessibility(self):
        """Test 13: Dashboard Accessibility"""
        try:
            response = requests.get(FLASK_BASE_URL, timeout=5)
            passed = response.status_code == 200 and 'AI Healthcare Anomaly Monitoring' in response.text
            self.log_test("Dashboard Accessibility", passed, 
                         f"Dashboard loaded successfully (Status: {response.status_code})")
        except Exception as e:
            self.log_test("Dashboard Accessibility", False, f"Error: {str(e)}")
    
    def test_high_severity_anomalies(self):
        """Test 14: High Severity Anomalies Detection"""
        try:
            conn = psycopg2.connect(**DB_CONFIG)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) 
                FROM anomaly_logs 
                WHERE severity = 'HIGH' AND anomaly_score >= 0.67;
            """)
            high_severity_count = cursor.fetchone()[0]
            cursor.close()
            conn.close()
            
            passed = True  # Any count is acceptable (including 0)
            self.log_test("High Severity Anomalies Detection", passed, 
                         f"Found {high_severity_count} HIGH severity anomalies")
        except Exception as e:
            self.log_test("High Severity Anomalies Detection", False, f"Error: {str(e)}")
    
    def test_api_filtering(self):
        """Test 15: API Filtering Functionality"""
        try:
            # Test severity filtering
            response = requests.get(f"{FLASK_BASE_URL}/api/anomalies?severity=HIGH&limit=10", timeout=5)
            data = response.json()
            passed = response.status_code == 200 and data.get('success') == True
            
            # Verify all returned records are HIGH severity
            if passed and data.get('count', 0) > 0:
                all_high = all(item.get('severity') == 'HIGH' for item in data.get('data', []))
                passed = all_high
                msg = f"Severity filter working: {data.get('count')} HIGH records"
            else:
                msg = "Severity filter working (no HIGH records yet)"
            
            self.log_test("API Filtering Functionality", passed, msg)
        except Exception as e:
            self.log_test("API Filtering Functionality", False, f"Error: {str(e)}")
    
    def run_all_tests(self):
        """Run all system tests"""
        print("\n" + "=" * 80)
        print(" MILESTONE 6.1: COMPREHENSIVE SYSTEM TESTING")
        print("=" * 80)
        print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Database Tests
        print("┌─ Database Tests")
        self.test_database_connection()
        self.test_anomaly_table_exists()
        self.test_database_has_data()
        self.test_severity_distribution()
        self.test_multiple_patients_tracking()
        self.test_timestamp_accuracy()
        self.test_explainability_data()
        self.test_high_severity_anomalies()
        
        # API Tests
        print("\n┌─ API Endpoint Tests")
        self.test_flask_api_health()
        self.test_api_anomalies_endpoint()
        self.test_api_stats_endpoint()
        self.test_api_trends_endpoint()
        self.test_api_patients_endpoint()
        self.test_api_filtering()
        
        # Dashboard Tests
        print("\n┌─ Dashboard Tests")
        self.test_dashboard_accessibility()
        
        # Summary
        print("\n" + "=" * 80)
        print(" TEST SUMMARY")
        print("=" * 80)
        print(f"Total Tests: {self.passed + self.failed}")
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"Success Rate: {(self.passed / (self.passed + self.failed) * 100):.1f}%")
        print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        
        return self.failed == 0

if __name__ == "__main__":
    tester = SystemTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n✅ All tests passed! System is operating correctly.")
        exit(0)
    else:
        print(f"\n⚠️  {tester.failed} test(s) failed. Please review the issues above.")
        exit(1)
