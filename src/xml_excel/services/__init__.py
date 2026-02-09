"""
Services module - Core business logic for XML processing and schema grouping.
"""

from .parser import flatten_dict, parse_xml_file, parse_and_flatten_xml
from .grouper import (
    extract_fields_from_rows,
    calculate_field_similarity,
    group_files_by_schema,
    prepare_dataframes_from_groups,
    generate_sheet_names,
)

__all__ = [
    "flatten_dict",
    "parse_xml_file",
    "parse_and_flatten_xml",
    "extract_fields_from_rows",
    "calculate_field_similarity",
    "group_files_by_schema",
    "prepare_dataframes_from_groups",
    "generate_sheet_names",
]
