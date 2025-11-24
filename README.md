# Unlogrotator

A Python tool for recombining logs that have been rotated using `logrotate`.

## Scenario

Apache web server logs are commonly stored in a location like
`/var/log/apache2`. The logs will often be logically separated into files by
host and/or log type. For example, your configuration may produce multiple log
files like...

- `/var/log/apache2/example.com.http.access.log`
- `/var/log/apache2/example.com.http.error.log`
- `/var/log/apache2/example.com.ssl.access.log`
- `/var/log/apache2/example.com.ssl.error.log`

These files are commonly further separated by date automatically by `logrotate`.
In this case, `/var/log/apache2` would contain one file per host, per type, per
day. They might look like...

- `/var/log/apache2/example.com.http.access.log`
- `/var/log/apache2/example.com.http.access.log.1`
- `/var/log/apache2/example.com.http.access.log.2.gz`
- `/var/log/apache2/example.com.http.access.log.3.gz`
- `/var/log/apache2/example.com.http.access.log.4.gz`
- `/var/log/apache2/example.com.http.access.log.5.gz`
- `/var/log/apache2/example.com.http.access.log.6.gz`
- `/var/log/apache2/example.com.http.access.log.7.gz`
- `/var/log/apache2/example.com.http.access.log.8.gz`
- `/var/log/apache2/example.com.http.access.log.9.gz`
- and many more.

`logrotate` is often configured to rotate daily, keeping the most recent log as
`.log`, the next most recent as `.log.1`, and further logs gzipped as
`.log.2.gz` and so on.

## The Problem

You may want to obtain an "un-logrotated" version of each log for automatic or
manual review. This is complicated by the fact that each log is split across
multiple files, some of them gzipped and some of them not.

## The Solution

This script takes a collection of logrotated log files and recombines them into
a single file per host and type. Any files with matching filenames (excluding
the `.log`, `.log.n`, and `.log.n.gz` parts) are merged into a single file.

### How It Works

Files are grouped by their base name (e.g., all files matching `example.com.http.access.log*` are grouped together).

Files are combined in chronological order, with the oldest rotations first. The script sorts files by rotation number:

- `.log` (current, rotation 0) - written last
- `.log.1` (rotation 1) - written second-to-last
- `.log.2.gz` (rotation 2) - written earlier
- `.log.3.gz` (rotation 3) - written even earlier
- And so on...

Gzipped files (`.gz`) are automatically decompressed during processing.

Files with encoding errors are handled gracefully using UTF-8 with error replacement, ensuring the process continues even with corrupted log entries.

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only Python standard library)

## Installation

Clone this repository:

```bash
git clone https://github.com/travishorn/unlogrotator
```

## Usage

### Basic Usage

Unlogrotate the logs:

```bash
python unlogrotate.py /var/log/apache2
```

The `output/` directory now contains unlogrotated logs.

### Command-Line Arguments

The script accepts two optional positional arguments:

1. **`logs_path`** (optional): Path to the directory containing logrotated log
   files. Defaults to `logs/` if not specified.

2. **`output_path`** (optional): Path to the directory where combined logs will
   be written. Defaults to `output/` if not specified.

### Example Output

When you run the script, you'll see progress information:

```
Logs directory: /var/log/apache2
Output directory: output

Processing example.com.http.access.log...
  Reading example.com.http.access.log.10.gz...
  Reading example.com.http.access.log.9.gz...
  Reading example.com.http.access.log.8.gz...
  ...
  Reading example.com.http.access.log.1...
  Reading example.com.http.access.log...
  Combined 11 file(s) into example.com.http.access.log (1,234,567 lines)
Processing example.com.http.error.log...
  ...
Combined logs written to: output
```

## Troubleshooting

### Error: Logs directory not found

If you see this error, make sure the path to your logs directory is correct:

```bash
Error: Logs directory not found: /path/to/logs
```

Verify the path exists and is accessible. Use absolute paths if you're unsure.

### Large Log Files

For very large log files (hundreds of MB or GB), the script may take some time
to process. The script processes files sequentially and loads each file into
memory, so ensure you have sufficient RAM.

If you're working with extremely large logs, consider processing
subsets of files or using the script on a machine with more memory.

### Permission Errors

If you encounter permission errors when reading log files, ensure you have read permissions for the log files. You may need to use `sudo`:

```bash
sudo python unlogrotate.py /var/log/apache2
```

### Encoding Issues

The script handles encoding errors automatically by replacing problematic
characters. If you notice missing or corrupted characters in the output, the
original log files may contain non-UTF-8 data.

## Performance Notes

- The script processes files sequentially (one at a time)
- Gzipped files are decompressed on-the-fly during processing
- Memory usage depends on the size of individual log files
- Processing time scales linearly with the number and size of log files

## License

The MIT License

Copyright 2025 Travis Horn

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the “Software”), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
