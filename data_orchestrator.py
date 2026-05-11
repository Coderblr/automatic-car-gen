import pandas as pd
from generators.base_generator import DataGenerator
from utils.excel_util import read_schema_excel, write_data_to_excel
import os
import uuid

class DataOrchestrator:
    def __init__(self, upload_dir, output_dir):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.id_registry = {} # Global registry for referential integrity

    def process(self, schema_filename, num_records):
        schema_path = os.path.join(self.upload_dir, schema_filename)
        schema_data = read_schema_excel(schema_path)
        
        generated_tables = {}
        
        # We process tables. To maintain referential integrity, 
        # we'll use a shared registry across all tables.
        
        for table_name, columns in schema_data.items():
            table_rows = []
            
            for i in range(num_records):
                # For each row, we create a row-specific shared state 
                # but we also want to pull from the global id_registry 
                # if we want to LINK different tables.
                
                # Logic: If a column is an ID type, we might want to:
                # 1. Create a new one if it's the first time we see it for this row index across all tables?
                # Actually, simpler: For a given row index `i`, we use the same IDs across all tables.
                
                if i not in self.id_registry:
                    self.id_registry[i] = {}
                
                generator = DataGenerator(shared_state=self.id_registry[i])
                row_data = {}
                
                for col_info in columns:
                    val = generator.generate_value(
                        col_info["column"], 
                        col_info["base_type"], 
                        col_info["length"]
                    )
                    row_data[col_info["column"]] = val
                
                table_rows.append(row_data)
            
            generated_tables[table_name] = pd.DataFrame(table_rows)
            
        # Save output
        output_filename = f"generated_data_{uuid.uuid4().hex}.xlsx"
        output_path = os.path.join(self.output_dir, output_filename)
        write_data_to_excel(generated_tables, output_path)
        
        return output_filename
