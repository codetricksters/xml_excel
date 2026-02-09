"""
Excel Export Module

This module handles exporting grouped DataFrames to Excel (.xlsx) files.

Approach:
- Use openpyxl for low-level Excel control
- Create a single .xlsx file with multiple worksheets
- Each worksheet corresponds to one schema group
- Apply formatting for readability
- Handle column width optimization
"""

from typing import Dict, Optional, Tuple
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from io import BytesIO


def create_excel_from_dataframes(
    dataframes: Dict[int, pd.DataFrame],
    sheet_names: Dict[int, str],
    apply_formatting: bool = True,
) -> BytesIO:
    """
    Create an Excel workbook from multiple DataFrames.

    Args:
        dataframes: Dictionary mapping group_id to DataFrame
        sheet_names: Dictionary mapping group_id to worksheet name
        apply_formatting: Whether to apply header formatting and auto-fit columns

    Returns:
        BytesIO object containing the Excel file

    Raises:
        ValueError: If dataframes and sheet_names don't match
    """
    if set(dataframes.keys()) != set(sheet_names.keys()):
        raise ValueError("Dataframe and sheet_names keys must match")

    # Create a new workbook
    wb = Workbook()
    wb.remove(wb.active)  # Remove default sheet

    # Define styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(
        start_color="366092", end_color="366092", fill_type="solid"
    )
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Process each group
    for group_id, df in dataframes.items():
        sheet_name = sheet_names[group_id]

        # Create worksheet
        ws = wb.create_sheet(title=sheet_name)

        # Write headers
        if not df.empty:
            for col_idx, column_name in enumerate(df.columns, 1):
                cell = ws.cell(row=1, column=col_idx, value=column_name)

                if apply_formatting:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = header_alignment
                    cell.border = thin_border

            # Write data rows
            for row_idx, (_, row_data) in enumerate(df.iterrows(), 2):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)

                    if apply_formatting:
                        cell.alignment = Alignment(vertical="top", wrap_text=True)
                        cell.border = thin_border

            # Auto-fit column widths
            if apply_formatting:
                _auto_fit_columns(ws, df)
        else:
            # Empty DataFrame - just create column headers
            ws.cell(row=1, column=1, value="No data")

    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def _auto_fit_columns(ws, df: pd.DataFrame, max_width: int = 50) -> None:
    """
    Auto-fit column widths based on content.

    Args:
        ws: openpyxl worksheet
        df: pandas DataFrame
        max_width: Maximum column width
    """
    for col_idx, column_name in enumerate(df.columns, 1):
        max_length = len(str(column_name))

        # Check all values in column
        for row_idx in range(2, len(df) + 2):
            cell = ws.cell(row=row_idx, column=col_idx)
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))

        # Set width with some padding
        adjusted_width = min(max_length + 2, max_width)
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = adjusted_width


def export_to_excel_bytes(
    file_data: Dict[str, list],
    sheet_names: Optional[Dict[int, str]] = None,
    include_metadata: bool = False,
) -> Tuple[BytesIO, Dict[str, any]]:
    """
    Complete export pipeline from file data to Excel bytes.

    Args:
        file_data: Dictionary mapping filename to list of row dicts
        sheet_names: Pre-generated sheet names (optional)
        include_metadata: Whether to include metadata in response

    Returns:
        Tuple of (BytesIO excel file, metadata dict)
    """
    # Import using absolute path
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parent.parent))

    from processors.schema_grouper import (
        group_files_by_schema,
        prepare_dataframes_from_groups,
        generate_sheet_names,
    )

    # Group files by schema
    groups = group_files_by_schema(file_data, similarity_threshold=0.7)

    # Prepare DataFrames
    dataframes = prepare_dataframes_from_groups(groups)

    # Generate sheet names if not provided
    if sheet_names is None:
        sheet_names = generate_sheet_names(groups, use_filenames=True)

    # Create Excel file
    excel_bytes = create_excel_from_dataframes(dataframes, sheet_names)

    # Prepare metadata
    metadata = {
        "groups_count": len(groups),
        "total_rows": sum(len(rows) for rows in file_data.values()),
        "total_files": len(file_data),
        "sheet_names": sheet_names,
        "group_info": {
            group_id: {
                "files": group["files"],
                "row_count": len(group["rows"]),
                "field_count": len(group["fields"]),
            }
            for group_id, group in groups.items()
        },
    }

    return excel_bytes, metadata
