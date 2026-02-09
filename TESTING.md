# Testing Guide

This document provides comprehensive testing procedures for the XML to Excel Converter application.

## Quick Start Testing

### 1. Unit Testing - XML Parser

```python
from parsers.xml_parser import flatten_dict, parse_xml_string

# Test 1: Simple nested dictionary
test_dict = {
    'person': {
        'name': 'John',
        'email': 'john@example.com'
    }
}
result = flatten_dict(test_dict)
assert result == {'person.name': 'John', 'person.email': 'john@example.com'}
print("✓ Test 1 passed: Simple flattening")

# Test 2: Deep nesting
deep_dict = {
    'a': {
        'b': {
            'c': {
                'd': 'value'
            }
        }
    }
}
result = flatten_dict(deep_dict)
assert result == {'a.b.c.d': 'value'}
print("✓ Test 2 passed: Deep nesting")

# Test 3: XML string parsing
xml_str = """<?xml version="1.0"?>
<root>
    <item>
        <id>1</id>
        <name>Test</name>
    </item>
</root>"""
result = parse_xml_string(xml_str)
assert 'root' in result
print("✓ Test 3 passed: XML parsing")
```

### 2. Unit Testing - Schema Grouper

```python
from processors.schema_grouper import (
    extract_fields_from_rows,
    calculate_field_similarity
)

# Test 1: Field extraction
rows = [
    {'name': 'Alice', 'email': 'alice@example.com', 'age': 30},
    {'name': 'Bob', 'email': 'bob@example.com', 'age': 25},
]
fields = extract_fields_from_rows(rows)
assert fields == {'name', 'email', 'age'}
print("✓ Test 1 passed: Field extraction")

# Test 2: Similarity calculation
fields_a = {'name', 'email', 'phone'}
fields_b = {'name', 'email', 'address'}
similarity = calculate_field_similarity(fields_a, fields_b)
# 2 common fields, 4 total unique = 2/4 = 0.5
assert similarity == 0.5
print("✓ Test 2 passed: Similarity calculation")
```

### 3. Integration Testing - Full Pipeline

#### Test with Sample Files

The `test_files/` directory contains sample XML files:

```
test_files/
├── customers_schema1.xml    (6 fields, 3 records)
├── customers_schema2.xml    (6 fields, different names, 3 records)
├── products.xml             (6 fields, different schema, 3 records)
└── orders.xml               (nested structure, 3 records)
```

**Expected Behavior:**
- `customers_schema1.xml` and `customers_schema2.xml` should GROUP TOGETHER (same fields)
- `products.xml` should be SEPARATE (different schema)
- `orders.xml` should be SEPARATE (nested structure different)

#### Run Integration Test

```bash
# Start the app
python main.py

# In another terminal, run the example
python example_usage.py
```

**Expected Output:**
```
Step 1: Reading and parsing XML files...
  Processing customers_schema1.xml...
    ✓ 3 rows extracted
  Processing customers_schema2.xml...
    ✓ 3 rows extracted
  Processing orders.xml...
    ✓ 3 rows extracted
  Processing products.xml...
    ✓ 3 rows extracted

Parsed 4 files successfully

Step 2: Grouping files by schema similarity...

  Group 0:
    Files: customers_schema1.xml, customers_schema2.xml
    Fields: 6 (country, email, full_name, id, ...)
    Total rows: 6

  Group 1:
    Files: orders.xml
    Fields: 8 (customer_id, order_date, ...)
    Total rows: 3

  Group 2:
    Files: products.xml
    Fields: 6 (category, price, sku, ...)
    Total rows: 3

Step 3: Preparing DataFrames...
  Group 0: 6 rows × 6 columns
  Group 1: 3 rows × 8 columns
  Group 2: 3 rows × 6 columns

Step 4: Generating sheet names...
  Group 0: 'customers schema1 + customers schema2'
  Group 1: 'Schema_2'
  Group 2: 'Schema_3'

Step 5: Creating Excel file...
  ✓ Excel file saved: output_example.xlsx
    File size: 8,432 bytes

SUMMARY
==================================================
Total files processed: 4
Schema groups created: 3
Total rows in Excel: 12
Total sheets: 3
```

## Web Interface Testing

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Start the application
python main.py

# Open browser
# http://localhost:5000
```

### Test Cases

#### Test 1: Single File Upload
1. Select `test_files/customers_schema1.xml`
2. Click "Convert to Excel"
3. **Expected**: Excel downloads with 1 sheet, 3 rows of data

#### Test 2: Multiple Similar Files
1. Select both:
   - `test_files/customers_schema1.xml`
   - `test_files/customers_schema2.xml`
2. Click "Convert to Excel"
3. **Expected**:
   - Excel downloads
   - Single worksheet named something like "customers schema1 + customers schema2"
   - 6 rows total (3 from each)
   - All fields from both files present

#### Test 3: Different Schemas
1. Select:
   - `test_files/customers_schema1.xml`
   - `test_files/products.xml`
2. Click "Convert to Excel"
3. **Expected**:
   - Excel downloads  
   - Two worksheets (different schemas)
   - No empty columns (no customer fields in products sheet, etc.)

#### Test 4: Complex Nested Data
1. Select: `test_files/orders.xml`
2. Click "Convert to Excel"
3. **Expected**:
   - Excel downloads
   - Nested address fields flattened: `shipping_address.street`, `shipping_address.city`, etc.
   - Clean readable format

#### Test 5: Error Handling - Invalid XML
1. Create a file `invalid.xml`:
   ```xml
   <?xml version="1.0"?>
   <root>
     <unclosed_tag>
   </root>
   ```
2. Try to upload
3. **Expected**: Error message "XML Error: ..."

#### Test 6: Error Handling - Empty File
1. Create an empty file `empty.xml`
2. Try to upload
3. **Expected**: Error message about empty file

#### Test 7: Error Handling - Non-XML File
1. Try to upload a `.txt` or `.pdf` file
2. **Expected**: Error message about invalid file type

#### Test 8: File Size Limit
1. Create a large XML file (>10MB)
2. Try to upload
3. **Expected**: Error message about file size

#### Test 9: Multiple File Limit
1. Try to upload 21 files
2. **Expected**: Error message about max 20 files

#### Test 10: Mixed Success/Failure
1. Select:
   - Valid file: `test_files/customers_schema1.xml`
   - Invalid file: `invalid.xml`
   - Valid file: `test_files/products.xml`
2. Click "Convert to Excel"
3. **Expected**:
   - Excel downloads with 2 files processed
   - Warning shown about `invalid.xml` failure

## Performance Testing

### Large File Test

Create test files of varying sizes:

```python
# test_large_xml.py
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

def create_large_xml(num_records=1000):
    """Create a large XML file for testing"""
    root = ET.Element('records')
    
    for i in range(num_records):
        record = ET.SubElement(root, 'record')
        
        ET.SubElement(record, 'id').text = str(i + 1)
        ET.SubElement(record, 'name').text = f'User {i + 1}'
        ET.SubElement(record, 'email').text = f'user{i+1}@example.com'
        ET.SubElement(record, 'salary').text = str(50000 + (i * 100))
        ET.SubElement(record, 'department').text = ['Sales', 'Engineering', 'HR', 'Finance'][i % 4]
        ET.SubElement(record, 'hire_date').text = str(
            (datetime(2023, 1, 1) + timedelta(days=i % 365)).date()
        )
    
    tree = ET.ElementTree(root)
    tree.write('test_files/large_1000_records.xml', encoding='utf-8', xml_declaration=True)
    print(f"Created large_1000_records.xml with {num_records} records")

create_large_xml(1000)
```

**Test Results Expected:**
- 1000 records: < 1 second processing time
- 10MB file: < 5 seconds processing time
- Memory usage: < 500MB

## Automated Test Suite

Save as `test_suite.py`:

```python
#!/usr/bin/env python3
"""Automated test suite for XML Excel Converter"""

import unittest
import tempfile
from pathlib import Path
from parsers.xml_parser import flatten_dict, parse_and_flatten_xml
from processors.schema_grouper import (
    calculate_field_similarity,
    group_files_by_schema,
    prepare_dataframes_from_groups
)


class TestXMLParser(unittest.TestCase):
    """Test XML parsing and flattening"""
    
    def test_flatten_simple_dict(self):
        """Test flattening a simple nested dictionary"""
        d = {'person': {'name': 'John', 'age': 30}}
        result = flatten_dict(d)
        self.assertEqual(result, {'person.name': 'John', 'person.age': 30})
    
    def test_flatten_deep_nesting(self):
        """Test flattening deeply nested structure"""
        d = {'a': {'b': {'c': {'d': 'value'}}}}
        result = flatten_dict(d)
        self.assertEqual(result, {'a.b.c.d': 'value'})
    
    def test_parse_valid_xml(self):
        """Test parsing valid XML"""
        xml = b"""<?xml version="1.0"?>
        <root><item><id>1</id></item></root>"""
        result = parse_and_flatten_xml(xml)
        self.assertEqual(len(result), 1)
        self.assertIn('item.id', result[0])


class TestSchemaGrouper(unittest.TestCase):
    """Test schema detection and grouping"""
    
    def test_identical_schemas_group_together(self):
        """Files with identical schemas should group together"""
        file_data = {
            'file1.xml': [{'a': 1, 'b': 2}, {'a': 3, 'b': 4}],
            'file2.xml': [{'a': 5, 'b': 6}]
        }
        groups = group_files_by_schema(file_data, similarity_threshold=0.9)
        # Should be 1 group (both have same fields)
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0]['files']), 2)
    
    def test_different_schemas_separate(self):
        """Files with completely different schemas should be separate"""
        file_data = {
            'file1.xml': [{'a': 1, 'b': 2}],
            'file2.xml': [{'x': 10, 'y': 20}]
        }
        groups = group_files_by_schema(file_data, similarity_threshold=0.5)
        # Should be 2 groups (no common fields)
        self.assertEqual(len(groups), 2)
    
    def test_similarity_calculation(self):
        """Test Jaccard similarity calculation"""
        set_a = {'id', 'name', 'email'}
        set_b = {'id', 'name', 'phone'}
        similarity = calculate_field_similarity(set_a, set_b)
        # {id, name} intersection, {id, name, email, phone} union = 2/4 = 0.5
        self.assertAlmostEqual(similarity, 0.5)


if __name__ == '__main__':
    unittest.main()
```

Run tests:
```bash
python -m pytest test_suite.py -v
# or
python -m unittest test_suite.py -v
```

## Manual Verification Checklist

- [ ] Application starts without errors
- [ ] Web interface loads in browser
- [ ] File upload area visible and clickable
- [ ] Can select files via dialog
- [ ] Can drag & drop files
- [ ] File list updates correctly
- [ ] Can remove individual files
- [ ] Can clear all files
- [ ] Submit button enabled/disabled appropriately
- [ ] Excel file downloads when processing completes
- [ ] Downloaded file is valid Excel format
- [ ] Worksheets created correctly
- [ ] Data displayed correctly in worksheets
- [ ] Headers formatted properly
- [ ] Column widths auto-fitted
- [ ] No error messages for valid input
- [ ] Error messages clear for invalid input
- [ ] Performance acceptable (< 5 seconds typical)
- [ ] Browser console shows no JavaScript errors
- [ ] Server logs show no Python errors

---

**Last Updated**: 2024-02-09
