#!/usr/bin/env python3
"""
APMS Anomaly Simulation Test Script
Demonstrates various anomaly patterns and API integration
"""

import requests
import time
import json
import sys
import os

# Configuration
API_BASE = "http://localhost:8000"
TEST_MACHINE = "M001"  # Use existing machine code instead of edge01

def test_anomaly_api():
    """Test the machine anomaly API endpoints"""
    print("🧪 Testing Machine Anomaly API...")

    # Test trigger anomaly
    anomaly_data = {
        "anomaly_type": "overheat",
        "severity": "high",
        "duration_minutes": 5
    }

    try:
        response = requests.post(
            f"{API_BASE}/machines/{TEST_MACHINE}/trigger_anomaly",
            json=anomaly_data
        )

        if response.status_code == 200:
            print("✅ Anomaly triggered successfully")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Failed to trigger anomaly: {response.status_code}")
            print(f"   Response: {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"❌ API connection failed: {e}")
        return False

    return True

def test_machine_status():
    """Test machine status endpoint"""
    print("📊 Testing Machine Status API...")

    try:
        response = requests.get(f"{API_BASE}/machines/{TEST_MACHINE}/status")

        if response.status_code == 200:
            status = response.json()
            print("✅ Machine status retrieved")
            print(f"   Status: {status.get('status', 'unknown')}")
            print(f"   Active Anomalies: {len(status.get('active_anomalies', []))}")
        else:
            print(f"❌ Failed to get machine status: {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"❌ API connection failed: {e}")

def test_maintenance_event():
    """Test maintenance event creation"""
    print("🔧 Testing Maintenance Event API...")

    maintenance_data = {
        "event_type": "preventive_maintenance",
        "description": "Scheduled maintenance after anomaly detection",
        "technician": "Auto-System",
        "estimated_duration_hours": 2
    }

    try:
        response = requests.post(
            f"{API_BASE}/machines/{TEST_MACHINE}/maintenance_event",
            json=maintenance_data
        )

        if response.status_code == 200:
            print("✅ Maintenance event created")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Failed to create maintenance event: {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"❌ API connection failed: {e}")

def test_downtime_simulation():
    """Test downtime simulation"""
    print("⏸️  Testing Downtime Simulation API...")

    downtime_data = {
        "reason": "anomaly_response_test",
        "duration_minutes": 10,
        "operator": "Test System"
    }

    try:
        response = requests.post(
            f"{API_BASE}/machines/{TEST_MACHINE}/simulate_downtime",
            json=downtime_data
        )

        if response.status_code == 200:
            print("✅ Downtime simulation started")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Failed to simulate downtime: {response.status_code}")

    except requests.exceptions.RequestException as e:
        print(f"❌ API connection failed: {e}")

def demonstrate_anomaly_patterns():
    """Demonstrate different anomaly patterns"""
    print("🎭 Demonstrating Anomaly Patterns...")

    patterns = [
        {"type": "overheat", "severity": "high", "description": "Temperature spike"},
        {"type": "vibration", "severity": "medium", "description": "Vibration increase"},
        {"type": "power_spike", "severity": "low", "description": "Power consumption spike"},
        {"type": "efficiency_drop", "severity": "medium", "description": "Efficiency degradation"}
    ]

    for pattern in patterns:
        print(f"   Triggering: {pattern['description']}")

        anomaly_data = {
            "anomaly_type": pattern["type"],
            "severity": pattern["severity"],
            "duration_minutes": 2
        }

        try:
            response = requests.post(
                f"{API_BASE}/machines/{TEST_MACHINE}/trigger_anomaly",
                json=anomaly_data
            )

            if response.status_code == 200:
                print(f"   ✅ {pattern['type']} anomaly triggered")
            else:
                print(f"   ❌ Failed to trigger {pattern['type']}")

        except requests.exceptions.RequestException:
            print(f"   ❌ Connection failed for {pattern['type']}")

        time.sleep(1)  # Brief pause between triggers

def main():
    """Main test execution"""
    print("🚀 APMS Anomaly Simulation Test Suite")
    print("=" * 40)

    # Check if API is running
    try:
        response = requests.get(f"{API_BASE}/docs", timeout=5)
        if response.status_code != 200:
            print("❌ API server not responding. Please start the FastAPI server first.")
            print("   Run: python -m uvicorn app.main:app --reload")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to API server. Please ensure it's running on localhost:8000")
        sys.exit(1)

    print("✅ API server is running")

    # Run tests
    test_anomaly_api()
    time.sleep(2)

    test_machine_status()
    time.sleep(1)

    test_maintenance_event()
    time.sleep(1)

    test_downtime_simulation()
    time.sleep(1)

    demonstrate_anomaly_patterns()

    print("\n🎉 Test suite completed!")
    print("📊 Check your Grafana dashboard to see the anomaly effects")
    print("🔍 Monitor the data generator logs for anomaly indicators")

if __name__ == "__main__":
    main()
