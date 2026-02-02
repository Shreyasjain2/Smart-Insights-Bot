"""
Example usage of the Smart Insights pipeline
"""
import asyncio
from pathlib import Path
from backend.pipeline import Pipeline
from backend.config import settings


async def main():
    """Example: Run complete pipeline"""
    
    # Example file path (replace with your actual file)
    file_path = Path("example_data.csv")
    
    if not file_path.exists():
        print(f"Please create a sample CSV file at {file_path}")
        print("Example CSV format:")
        print("name,age,salary,department")
        print("Alice,30,75000,Engineering")
        print("Bob,25,65000,Marketing")
        print("Charlie,35,85000,Engineering")
        return
    
    # Initialize pipeline
    pipeline = Pipeline()
    
    # Run pipeline
    file_id = "example_001"
    print(f"Running pipeline for {file_path}...")
    
    results = pipeline.run(file_path, file_id)
    
    # Print results
    print("\n=== Pipeline Results ===")
    print(f"Status: {results['status']}")
    
    if results['status'] == 'completed':
        print("\nStages completed:")
        for stage, info in results['stages'].items():
            print(f"  - {stage}: {info.get('status', 'unknown')}")
        
        if 'video' in results['stages']:
            video_path = results['stages']['video'].get('video_path')
            if video_path:
                print(f"\nVideo generated: {video_path}")
    else:
        print(f"Error: {results.get('error', 'Unknown error')}")


if __name__ == "__main__":
    asyncio.run(main())
