from services.data_orchestrator import DataOrchestrator
import os
import shutil

def main():
    # Setup
    upload_dir = "uploads"
    output_dir = "outputs"
    os.makedirs(upload_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)
    
    # Copy the schema we created to the upload dir so the orchestrator can find it
    schema_file = "sbi_test_schema.xlsx"
    if not os.path.exists(schema_file):
        print(f"Error: {schema_file} not found. Please run create_sbi_schema.py first.")
        return
        
    shutil.copy(schema_file, os.path.join(upload_dir, schema_file))
    
    # Initialize Orchestrator
    orchestrator = DataOrchestrator(upload_dir, output_dir)
    
    # Generate 100 records
    print("Generating 100 records for all SBI tables...")
    try:
        output_filename = orchestrator.process(schema_file, 100)
        print(f"Success! Generated data saved to: {os.path.join(output_dir, output_filename)}")
        print("\nYou can also use the web UI at http://localhost:8000 to generate more records.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
