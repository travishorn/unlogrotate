#!/usr/bin/env python3
"""
Log Unlogrotator

Combines logrotated logs (including gzip compressed files) and outputs them to
an output directory. Logs are grouped by their base name and combined in
chronological order (oldest rotation first).
"""

import gzip
import re
import argparse
from pathlib import Path
from collections import defaultdict
from typing import List


def get_base_log_name(filename: str) -> str:
    """
    Extract the base log name from a rotated log filename.
    
    Examples:
        error.log -> error.log
        error.log.1 -> error.log
        error.log.2.gz -> error.log
        example.com.http.access.log.10.gz -> example.com.http.access.log
    """
    # Remove .gz extension if present
    name = filename.replace('.gz', '')
    
    # Remove rotation number (e.g., .1, .2, .10)
    # Pattern matches .N where N is one or more digits at the end
    name = re.sub(r'\.\d+$', '', name)
    
    return name


def get_rotation_number(filename: str) -> int:
    """
    Extract the rotation number from a log filename.
    Returns 0 for the current log (no rotation number).
    
    Examples:
        error.log -> 0
        error.log.1 -> 1
        error.log.2.gz -> 2
    """
    # Remove .gz extension
    name = filename.replace('.gz', '')
    
    # Extract rotation number
    match = re.search(r'\.(\d+)$', name)
    if match:
        return int(match.group(1))
    
    return 0


def is_gzipped(filename: str) -> bool:
    """Check if a file is gzip compressed."""
    return filename.endswith('.gz')


def read_log_file(filepath: Path) -> List[str]:
    """
    Read a log file, handling both plain text and gzip compressed files.
    Returns a list of lines.
    """
    if is_gzipped(filepath.name):
        with gzip.open(filepath, 'rt', encoding='utf-8', errors='replace') as f:
            return f.readlines()
    else:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            return f.readlines()


def unlogrotate(logs_dir: Path, output_dir: Path):
    """
    Combine logrotated logs and write them to the output directory.
    
    Args:
        logs_dir: Directory containing the log files
        output_dir: Directory where combined logs will be written
    """
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Group files by base log name
    log_groups = defaultdict(list)
    
    # Scan logs directory
    for filepath in logs_dir.iterdir():
        if filepath.is_file():
            base_name = get_base_log_name(filepath.name)
            rotation_num = get_rotation_number(filepath.name)
            log_groups[base_name].append((rotation_num, filepath))
    
    # Process each log group
    for base_name, files in log_groups.items():
        print(f"Processing {base_name}...")
        
        # Sort by rotation number (0 = current, 1 = oldest rotation, etc.)
        # Higher rotation numbers are older, so we sort in descending order
        files.sort(key=lambda x: x[0], reverse=True)
        
        # Combine all files for this log group
        output_path = output_dir / base_name
        total_lines = 0
        
        try:
            with open(output_path, 'w', encoding='utf-8', errors='replace') as outfile:
                for rotation_num, filepath in files:
                    print(f"  Reading {filepath.name}...")
                    lines = read_log_file(filepath)
                    outfile.writelines(lines)
                    total_lines += len(lines)
            
            print(f"  Combined {len(files)} file(s) into {output_path.name} ({total_lines:,} lines)")
        except Exception as e:
            print(f"  ERROR processing {base_name}: {e}")
    
    print(f"\nCombined logs written to: {output_dir}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Combine logrotated logs (including gzip compressed files)'
    )
    parser.add_argument(
        'logs_path',
        nargs='?',
        default='logs',
        help='Path to the logs directory (default: logs)'
    )
    parser.add_argument(
        'output_path',
        nargs='?',
        default='output',
        help='Path to the output directory (default: output)'
    )
    
    args = parser.parse_args()
    
    script_dir = Path(__file__).parent
    logs_dir = script_dir / args.logs_path
    output_dir = script_dir / args.output_path
    
    if not logs_dir.exists():
        print(f"Error: Logs directory not found: {logs_dir}")
        return
    
    print(f"Logs directory: {logs_dir}")
    print(f"Output directory: {output_dir}\n")
    
    unlogrotate(logs_dir, output_dir)


if __name__ == '__main__':
    main()

