"""
Schema Grouping Module

This module handles grouping of XML files based on schema similarity.

Strategy:
1. Extract field names (columns) from each file
2. Calculate similarity between field sets
3. Group files that share similar schemas
4. Prevent unrelated schemas from being combined

The grouping ensures that:
- Files with the same fields are in the same DataFrame
- Files with partial field overlap are intelligently grouped
- Files with completely different schemas are separated
"""

from typing import Dict, List, Tuple, Set
from collections import defaultdict
import pandas as pd


def extract_fields_from_rows(rows: List[Dict[str, any]]) -> Set[str]:
    """
    Extract all field names (keys) from a list of row dictionaries.

    Args:
        rows: List of flattened row dictionaries

    Returns:
        Set of all field names present in the rows
    """
    fields = set()
    for row in rows:
        fields.update(row.keys())
    return fields


def calculate_field_similarity(
    fields1: Set[str], fields2: Set[str], method: str = "jaccard"
) -> float:
    """
    Calculate similarity between two field sets.

    Args:
        fields1: First set of field names
        fields2: Second set of field names
        method: Similarity metric - 'jaccard' or 'overlap'
                - jaccard: (intersection / union) ranges from 0 to 1
                - overlap: (intersection / min(len1, len2)) ranges from 0 to 1

    Returns:
        Similarity score between 0 and 1
    """
    intersection = len(fields1 & fields2)

    if method == "jaccard":
        union = len(fields1 | fields2)
        return intersection / union if union > 0 else 0.0
    elif method == "overlap":
        min_size = min(len(fields1), len(fields2))
        return intersection / min_size if min_size > 0 else 0.0
    else:
        raise ValueError(f"Unknown similarity method: {method}")


def group_files_by_schema(
    file_data: Dict[str, List[Dict[str, any]]],
    similarity_threshold: float = 0.7,
    similarity_method: str = "jaccard",
) -> Dict[int, Dict[str, any]]:
    """
    Group files by schema similarity.

    Args:
        file_data: Dictionary mapping filename to list of row dictionaries
        similarity_threshold: Minimum similarity score to group files together
                             (0 to 1, where 1 means identical schemas)
        similarity_method: Method for calculating similarity

    Returns:
        Dictionary mapping group_id to group info:
        {
            group_id: {
                'files': [list of filenames],
                'fields': set of all fields in the group,
                'rows': list of all rows in the group
            }
        }
    """
    if not file_data:
        return {}

    filenames = list(file_data.keys())
    field_sets = {
        filename: extract_fields_from_rows(file_data[filename])
        for filename in filenames
    }

    # Track which group each file belongs to
    file_to_group = {}
    groups: Dict[int, Dict[str, any]] = {}
    next_group_id = 0

    # Process files and assign to groups
    for i, filename1 in enumerate(filenames):
        if filename1 in file_to_group:
            continue

        # Start a new group with this file
        group_id = next_group_id
        next_group_id += 1
        file_to_group[filename1] = group_id
        groups[group_id] = {
            "files": [filename1],
            "fields": field_sets[filename1].copy(),
            "rows": file_data[filename1].copy(),
        }

        fields1 = field_sets[filename1]

        # Find other files that should belong to this group
        for filename2 in filenames[i + 1 :]:
            if filename2 in file_to_group:
                continue

            fields2 = field_sets[filename2]
            similarity = calculate_field_similarity(
                fields1, fields2, method=similarity_method
            )

            if similarity >= similarity_threshold:
                # Add to this group
                file_to_group[filename2] = group_id
                groups[group_id]["files"].append(filename2)
                groups[group_id]["fields"].update(fields2)
                groups[group_id]["rows"].extend(file_data[filename2])

    return groups


def get_schema_summary(fields: Set[str]) -> Dict[str, any]:
    """
    Generate a summary of a schema.

    Args:
        fields: Set of field names

    Returns:
        Dictionary with schema information
    """
    return {
        "field_count": len(fields),
        "fields": sorted(list(fields)),
        "sample_field": next(iter(fields)) if fields else None,
    }


def prepare_dataframes_from_groups(
    groups: Dict[int, Dict[str, any]],
) -> Dict[int, pd.DataFrame]:
    """
    Convert grouped data into pandas DataFrames.

    Args:
        groups: Dictionary of groups from group_files_by_schema()

    Returns:
        Dictionary mapping group_id to pandas DataFrame
    """
    dataframes = {}

    for group_id, group_info in groups.items():
        rows = group_info["rows"]

        if not rows:
            # Empty group - still create a DataFrame
            dataframes[group_id] = pd.DataFrame()
        else:
            # Create DataFrame from rows
            df = pd.DataFrame(rows)

            # Fill missing values with None (will appear as empty cells in Excel)
            df = df.fillna(value="")

            # Reorder columns alphabetically for cleaner output
            df = df[sorted(df.columns)]

            dataframes[group_id] = df

    return dataframes


def generate_sheet_names(
    groups: Dict[int, Dict[str, any]], use_filenames: bool = False
) -> Dict[int, str]:
    """
    Generate meaningful worksheet names for Excel output.

    Args:
        groups: Dictionary of groups
        use_filenames: If True, use grouped filenames. If False, use generic names.

    Returns:
        Dictionary mapping group_id to worksheet name
    """
    sheet_names = {}

    for group_id, group_info in groups.items():
        files = group_info["files"]
        field_count = len(group_info["fields"])

        if use_filenames and len(files) <= 3:
            # Use simplified filenames if not too many files
            names = [f.replace(".xml", "").replace("_", " ") for f in files]
            name = " + ".join(names[:2])
            if len(files) > 2:
                name += f" +{len(files) - 2}"
        else:
            # Use generic name with field count
            name = f"Schema_{group_id + 1}"

        # Excel sheet names have limits (31 characters)
        sheet_names[group_id] = name[:31]

    return sheet_names
