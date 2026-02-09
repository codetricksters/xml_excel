"""
XML Parser Module

This module handles XML file parsing and flattening nested structures into
flat dictionaries with dot-notation keys.

Strategy:
- Use xmltodict to convert XML to Python dictionaries
- Recursively traverse the dictionary structure
- Use dot notation for nested keys (e.g., 'parent.child.subchild')
- Handle lists/arrays by creating separate rows with indexed keys
"""

import xmltodict
from typing import Any, Dict, List, Tuple
from io import BytesIO


def flatten_dict(
    d: Dict[str, Any],
    parent_key: str = "",
    separator: str = ".",
    list_handling: str = "expand"
) -> Dict[str, Any]:
    """
    Flatten a nested dictionary using dot notation.
    
    Args:
        d: The dictionary to flatten
        parent_key: The prefix for keys (used in recursion)
        separator: The separator for nested keys (default: '.')
        list_handling: How to handle lists - 'expand' creates multiple rows,
                      'stringify' converts to string representation
    
    Returns:
        A flattened dictionary with dot-notation keys
        
    Example:
        >>> d = {'parent': {'child': 'value'}}
        >>> flatten_dict(d)
        {'parent.child': 'value'}
    """
    items: List[Tuple[str, Any]] = []
    
    for k, v in d.items():
        new_key = f"{parent_key}{separator}{k}" if parent_key else k
        
        if isinstance(v, dict):
            # Recursively flatten nested dictionaries
            items.extend(flatten_dict(v, new_key, separator, list_handling).items())
        elif isinstance(v, list):
            # Handle lists
            if list_handling == "expand" and len(v) > 0:
                # For now, we'll convert list to string representation
                # More complex: we could create multiple rows
                items.append((new_key, str(v)))
            else:
                items.append((new_key, str(v) if v else None))
        elif v is None or v == "":
            # Skip None or empty values to keep data clean
            items.append((new_key, None))
        else:
            items.append((new_key, v))
    
    return dict(items)


def parse_xml_string(xml_content: str) -> Dict[str, Any]:
    """
    Parse XML string into a Python dictionary.
    
    Args:
        xml_content: The XML content as a string
        
    Returns:
        Dictionary representation of the XML
        
    Raises:
        ValueError: If XML is invalid
    """
    try:
        parsed = xmltodict.parse(xml_content)
        return parsed
    except Exception as e:
        raise ValueError(f"Failed to parse XML: {str(e)}")


def parse_xml_file(file_content: bytes) -> Dict[str, Any]:
    """
    Parse XML from file bytes.
    
    Args:
        file_content: The file content as bytes
        
    Returns:
        Dictionary representation of the XML
        
    Raises:
        ValueError: If XML is invalid or file is empty
    """
    if not file_content or len(file_content.strip()) == 0:
        raise ValueError("XML file is empty")
    
    try:
        xml_string = file_content.decode('utf-8')
        return parse_xml_string(xml_string)
    except UnicodeDecodeError as e:
        raise ValueError(f"Failed to decode XML file: {str(e)}")


def extract_rows_from_parsed_xml(
    parsed_xml: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """
    Extract rows from parsed XML structure.
    
    If the XML has a root element containing multiple records/items,
    this function extracts them into a list of flattened dictionaries.
    
    Args:
        parsed_xml: The parsed XML dictionary from xmltodict
        
    Returns:
        List of flattened dictionaries, one per record
    """
    rows: List[Dict[str, Any]] = []
    
    # Get the root element (usually there's only one)
    if not parsed_xml:
        return rows
    
    # Get the first (and typically only) root element
    root_key = list(parsed_xml.keys())[0]
    root_value = parsed_xml[root_key]
    
    # If root contains a list, treat each item as a row
    if isinstance(root_value, list):
        for item in root_value:
            flattened = flatten_dict(item)
            rows.append(flattened)
    # If root contains a dict with repeating elements, extract them
    elif isinstance(root_value, dict):
        # Check if all keys point to lists (multiple records)
        all_lists = all(isinstance(v, list) for v in root_value.values())
        
        if all_lists:
            # Multiple items in different keys - combine them
            max_len = max(len(v) if isinstance(v, list) else 1 
                         for v in root_value.values())
            
            for i in range(max_len):
                row = {}
                for key, value in root_value.items():
                    if isinstance(value, list) and i < len(value):
                        flattened = flatten_dict({key: value[i]})
                        row.update(flattened)
                    elif not isinstance(value, list):
                        flattened = flatten_dict({key: value})
                        row.update(flattened)
                rows.append(row)
        else:
            # Single record
            flattened = flatten_dict(root_value)
            rows.append(flattened)
    else:
        # Simple scalar root - treat as single row
        rows.append(flatten_dict({root_key: root_value}))
    
    return rows


def parse_and_flatten_xml(file_content: bytes) -> List[Dict[str, Any]]:
    """
    Complete pipeline: parse XML and flatten into rows.
    
    Args:
        file_content: Raw file bytes from upload
        
    Returns:
        List of flattened row dictionaries
        
    Raises:
        ValueError: If XML is invalid or file is empty
    """
    parsed = parse_xml_file(file_content)
    rows = extract_rows_from_parsed_xml(parsed)
    return rows
