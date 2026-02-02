"""
Simple test script for API endpoints
"""
import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"


def test_upload(file_path: Path):
    """Test file upload"""
    print(f"Uploading {file_path}...")
    
    with open(file_path, 'rb') as f:
        files = {'file': (file_path.name, f, 'text/csv')}
        response = requests.post(f"{BASE_URL}/upload/", files=files)
    
    if response.status_code == 200:
        data = response.json()
        print(f"Upload successful! File ID: {data['file_id']}")
        return data['file_id']
    else:
        print(f"Upload failed: {response.text}")
        return None


def test_analyze(file_id: str):
    """Test data analysis"""
    print(f"Analyzing file {file_id}...")
    
    response = requests.post(
        f"{BASE_URL}/analyze/",
        json={"file_id": file_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"Analysis successful!")
        print(f"  Rows: {data['schema']['num_rows']}")
        print(f"  Columns: {data['schema']['num_columns']}")
        return True
    else:
        print(f"Analysis failed: {response.text}")
        return False


def test_generate_charts(file_id: str):
    """Test chart generation"""
    print(f"Generating charts for {file_id}...")
    
    response = requests.post(
        f"{BASE_URL}/generate_charts/",
        json={"file_id": file_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"Charts generated: {data['charts_generated']}")
        return True
    else:
        print(f"Chart generation failed: {response.text}")
        return False


def test_generate_video(file_id: str):
    """Test video generation"""
    print(f"Generating video for {file_id}...")
    
    response = requests.post(
        f"{BASE_URL}/generate_video/",
        json={"file_id": file_id}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"Video generated: {data['video_path']}")
        return True
    else:
        print(f"Video generation failed: {response.text}")
        return False


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_api.py <data_file.csv>")
        sys.exit(1)
    
    file_path = Path(sys.argv[1])
    
    if not file_path.exists():
        print(f"File not found: {file_path}")
        sys.exit(1)
    
    # Run tests
    file_id = test_upload(file_path)
    if file_id:
        if test_analyze(file_id):
            if test_generate_charts(file_id):
                test_generate_video(file_id)
