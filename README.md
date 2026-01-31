# PDFShift MCP Server

An MCP (Model Context Protocol) server for converting HTML/URLs to PDF and images using the [PDFShift API](https://pdfshift.io). Built with [FastMCP](https://github.com/jlowin/fastmcp).

## Features

- Convert HTML or URLs to PDF with full customization
- Convert to PNG, JPEG, and WEBP images
- Support for margins, headers, footers, and watermarks
- PDF protection and encryption
- Custom CSS/JavaScript injection
- Sandbox mode for free testing

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Set your PDFShift API key as an environment variable:

```bash
export PDFSHIFT_API_KEY="sk_your_api_key_here"
```

Get your API key at [https://pdfshift.io](https://pdfshift.io)

## Usage

### Run the server

```bash
python server.py
```

### Claude Desktop Configuration

Add to your Claude Desktop config (`~/.config/claude-desktop/claude_desktop_config.json` on Linux or `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "pdfshift": {
      "command": "python",
      "args": ["/absolute/path/to/server.py"],
      "env": {
        "PDFSHIFT_API_KEY": "sk_your_api_key_here"
      }
    }
  }
}
```

## Available Tools

### `convert_to_pdf`

Full-featured HTML/URL to PDF conversion with options for:
- Page format (A4, Letter, Legal, custom sizes)
- Orientation (portrait/landscape)
- Margins (top, right, bottom, left)
- Headers and footers
- Watermarks (text or image)
- PDF protection (passwords, print/copy restrictions)
- Custom CSS and JavaScript
- Page selection

### `convert_to_png` / `convert_to_jpeg` / `convert_to_webp`

Convert HTML/URL to image formats with options for:
- Full page capture
- Viewport dimensions
- Image quality (JPEG/WEBP)
- Custom CSS and JavaScript

### `convert_html_to_pdf_simple` / `convert_url_to_pdf_simple`

Simplified conversion tools with minimal options for quick conversions.

## Examples

### Simple PDF from HTML

```python
# Using the MCP tool
convert_html_to_pdf_simple(
    html="<h1>Hello World</h1><p>This is a PDF.</p>"
)
```

### PDF from URL with options

```python
convert_to_pdf(
    source="https://example.com",
    format="Letter",
    landscape=True,
    margin_top="20mm",
    margin_bottom="20mm",
    header_html="<div style='text-align:center;font-size:10px;'>Header</div>",
    footer_html="<div style='text-align:center;font-size:10px;'>Page {{page}}</div>"
)
```

### Screenshot as PNG

```python
convert_to_png(
    source="https://example.com",
    full_page=True,
    width=1920
)
```

## Sandbox Mode

Set `sandbox=True` on any conversion tool to test without using API credits. Sandbox documents have a watermark.

## License

MIT
