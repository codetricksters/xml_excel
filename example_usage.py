"""
Programmatic Usage Example

This module demonstrates how to use the XML Excel components
directly in Python code without the web interface.
"""

from pathlib import Path
from parsers.xml_parser import parse_and_flatten_xml
from processors.schema_grouper import (
    group_files_by_schema,
    prepare_dataframes_from_groups,
    generate_sheet_names
)
from exporters.excel_exporter import create_excel_from_dataframes


def example_programmatic_usage():
    """
    Example: Process XML files and export to Excel programmatically.
    """
    
    # Step 1: Read and parse XML files
    print("Step 1: Reading and parsing XML files...")
    
    test_files_dir = Path("test_files")
    file_data = {}
    
    for xml_file in test_files_dir.glob("*.xml"):
        print(f"  Processing {xml_file.name}...")
        with open(xml_file, 'rb') as f:
            content = f.read()
        
        try:
            rows = parse_and_flatten_xml(content)
            file_data[xml_file.name] = rows
            print(f"    ✓ {len(rows)} rows extracted")
        except ValueError as e:
            print(f"    ✗ Error: {e}")
    
    print(f"\nParsed {len(file_data)} files successfully\n")
    
    # Step 2: Group files by schema similarity
    print("Step 2: Grouping files by schema similarity...")
    
    groups = group_files_by_schema(
        file_data,
        similarity_threshold=0.7,
        similarity_method="jaccard"
    )
    
    for group_id, group_info in groups.items():
        print(f"\n  Group {group_id + 1}:")
        print(f"    Files: {', '.join(group_info['files'])}")
        print(f"    Fields: {len(group_info['fields'])} ({', '.join(sorted(list(group_info['fields'])[:5]))}...)")
        print(f"    Total rows: {len(group_info['rows'])}")
    
    # Step 3: Prepare DataFrames
    print(f"\n\nStep 3: Preparing DataFrames...")
    
    dataframes = prepare_dataframes_from_groups(groups)
    for group_id, df in dataframes.items():
        print(f"  Group {group_id + 1}: {len(df)} rows × {len(df.columns)} columns")
    
    # Step 4: Generate sheet names
    print(f"\nStep 4: Generating sheet names...")
    
    sheet_names = generate_sheet_names(groups, use_filenames=True)
    for group_id, name in sheet_names.items():
        print(f"  Group {group_id + 1}: '{name}'")
    
    # Step 5: Create Excel file
    print(f"\nStep 5: Creating Excel file...")
    
    excel_bytes = create_excel_from_dataframes(dataframes, sheet_names)
    
    # Save to disk
    output_file = Path("output_example.xlsx")
    with open(output_file, 'wb') as f:
        f.write(excel_bytes.getvalue())
    
    print(f"  ✓ Excel file saved: {output_file}")
    print(f"    File size: {output_file.stat().st_size:,} bytes")
    
    # Summary
    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)
    print(f"Total files processed: {len(file_data)}")
    print(f"Schema groups created: {len(groups)}")
    print(f"Total rows in Excel: {sum(len(df) for df in dataframes.values())}")
    print(f"Total sheets: {len(dataframes)}")


def example_custom_processing():
    """
    Example: Custom processing with different similarity thresholds.
    """
    from parsers.xml_parser import flatten_dict
    
    print("\n" + "="*50)
    print("EXAMPLE: Custom Flattening")
    print("="*50)
    
    # Example nested data
    nested = {
        'person': {
            'name': 'John Doe',
            'contact': {
                'email': 'john@example.com',
                'phones': {
                    'mobile': '555-1234',
                    'home': '555-5678'
                }
            },
            'address': {
                'street': '123 Main St',
                'city': 'Boston',
                'coordinates': {
                    'lat': 42.3601,
                    'lng': -71.0589
                }
            }
        }
    }
    
    flattened = flatten_dict(nested)
    
    print("\nOriginal nested structure:")
    import json
    print(json.dumps(nested, indent=2))
    
    print("\nFlattened structure (dot notation):")
    for key, value in sorted(flattened.items()):
        print(f"  {key}: {value}")


if __name__ == "__main__":
    print("\n" + "="*50)
    print("XML EXCEL PROGRAMMATIC USAGE EXAMPLES")
    print("="*50 + "\n")
    
    try:
        example_programmatic_usage()
        example_custom_processing()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
