# PDFShift MCP Server

An MCP (Model Context Protocol) server for creating PDFs and images using the [PDFShift API](https://pdfshift.io/).

## Features

- **Convert HTML to PDF** - Full support for page formatting, headers/footers, margins, watermarks, and password protection
- **Convert HTML to PNG** - Screenshot-style image capture with viewport and clip options
- **Convert HTML to JPEG** - Optimized JPEG output with quality control
- **Convert HTML to WebP** - Modern WebP format support

## Prerequisites

- Node.js 18 or higher
- A PDFShift API key (get one at [app.pdfshift.io](https://app.pdfshift.io/))

## Installation

```bash
cd pdfshift-mcp
npm install
npm run build
```

## Configuration

Set your PDFShift API key as an environment variable:

```bash
export PDFSHIFT_API_KEY=sk_your_api_key_here
```

### Claude Desktop Configuration

Add to your Claude Desktop config file (`~/.config/claude/claude_desktop_config.json` on Linux/macOS or `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "pdfshift": {
      "command": "node",
      "args": ["/path/to/pdfshift-mcp/dist/index.js"],
      "env": {
        "PDFSHIFT_API_KEY": "sk_your_api_key_here"
      }
    }
  }
}
```

## Available Tools

### convert_to_pdf

Convert HTML content or a URL to a PDF document.

**Required Parameters:**
- `source` (string): HTML content or URL to convert

**Optional Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `sandbox` | boolean | Test mode (includes watermark, doesn't use credits) |
| `landscape` | boolean | Use landscape orientation |
| `format` | string | Page format: Letter, Legal, Tabloid, A0-A5, or custom `{width}x{height}` |
| `margin` | string | Page margins (e.g., `10mm` or `10mm 20mm`) |
| `pages` | string | Pages to include: `3`, `1-5`, `4,5,6`, or `1-3,6,7` |
| `zoom` | number | Zoom level (0.1 to 2) |
| `header_html` | string | HTML content for page header |
| `header_height` | string | Header height (e.g., `48px`) |
| `footer_html` | string | HTML content for page footer |
| `footer_height` | string | Footer height (e.g., `48px`) |
| `author` | string | PDF metadata: author |
| `title` | string | PDF metadata: title |
| `subject` | string | PDF metadata: subject |
| `keywords` | string | PDF metadata: keywords |
| `protection_user_password` | string | Password to open the PDF |
| `protection_owner_password` | string | Password to modify the PDF |
| `protection_no_print` | boolean | Disable printing |
| `protection_no_copy` | boolean | Disable copying |
| `watermark_text` | string | Watermark text |
| `watermark_opacity` | number | Watermark opacity (0-100) |
| `watermark_rotation` | number | Watermark rotation in degrees |
| `css` | string | Additional CSS (URL or inline) |
| `javascript` | string | JavaScript to execute before conversion |
| `delay` | number | Delay in ms before capture (max 10000) |
| `timeout` | number | Timeout in seconds (max 900) |
| `wait_for` | string | Global function name to wait for |
| `wait_for_network` | boolean | Wait for network idle |
| `disable_javascript` | boolean | Disable JS execution |
| `lazy_load_images` | boolean | Trigger lazy-loaded images |
| `use_print` | boolean | Use print stylesheet |
| `disable_backgrounds` | boolean | Remove background images |
| `remove_blank` | boolean | Remove blank last page |

### convert_to_png / convert_to_jpeg / convert_to_webp

Convert HTML content or a URL to an image.

**Required Parameters:**
- `source` (string): HTML content or URL to convert

**Optional Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `sandbox` | boolean | Test mode |
| `viewport` | string | Viewport size `{width}x{height}` in pixels (default: 1280x1024) |
| `fullpage` | boolean | Capture full scrollable page |
| `css_selector` | string | CSS selector of element to capture |
| `clip_x` | number | Clip region X coordinate |
| `clip_y` | number | Clip region Y coordinate |
| `clip_width` | number | Clip region width |
| `clip_height` | number | Clip region height |
| `quality` | number | Image quality for JPEG (10-100) |
| `dpi` | number | DPI scaling: 1, 2, or 4 |
| `transparent` | boolean | Transparent background (PNG only) |
| `css` | string | Additional CSS |
| `javascript` | string | JavaScript to execute |
| `delay` | number | Delay before capture |
| `timeout` | number | Page load timeout |
| `wait_for` | string | Function to wait for |
| `wait_for_network` | boolean | Wait for network idle |
| `disable_javascript` | boolean | Disable JS |
| `lazy_load_images` | boolean | Trigger lazy loading |
| `use_print` | boolean | Use print stylesheet |

## Usage Examples

### Convert a URL to PDF

```
Convert https://example.com to PDF with A4 format
```

### Convert HTML to PDF with custom styling

```
Convert this HTML to PDF:
<html>
  <body>
    <h1>Hello World</h1>
    <p>This is a test document.</p>
  </body>
</html>

Use landscape orientation and add 20mm margins.
```

### Generate a PDF with header and footer

```
Convert https://example.com to PDF with:
- Header: "<div style='text-align: center'>My Company</div>"
- Footer: "<div style='text-align: center'>Page {page}</div>"
- A4 format with 15mm margins
```

### Screenshot a webpage

```
Take a full-page PNG screenshot of https://example.com
```

### Capture a specific element

```
Convert https://example.com to PNG, capturing only the element with CSS selector "#main-content"
```

## Output

All tools return the generated file as a Base64-encoded string. You can:
1. Save it to a file by decoding the Base64
2. Use it directly in applications that accept Base64 data

## Sandbox Mode

Use `sandbox: true` for testing without consuming credits. Sandbox documents include a watermark and are limited to 10 per minute.

## Rate Limits

- Free accounts: 10 conversions/day, 30-second timeout, 2MB max
- Paid accounts: Higher limits based on plan

## License

MIT
