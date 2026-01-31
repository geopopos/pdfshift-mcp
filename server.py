"""
PDFShift MCP Server

An MCP server for converting HTML to PDF, PNG, JPEG, and WEBP using the PDFShift API.
"""

import base64
import os
from typing import Optional

import httpx
from fastmcp import FastMCP
from pydantic import BaseModel, Field

# Initialize FastMCP server
mcp = FastMCP(
    name="pdfshift",
    instructions="""
    PDFShift MCP Server for converting HTML/URLs to PDF and images.

    Available tools:
    - convert_to_pdf: Convert HTML or URL to PDF
    - convert_to_png: Convert HTML or URL to PNG image
    - convert_to_jpeg: Convert HTML or URL to JPEG image
    - convert_to_webp: Convert HTML or URL to WEBP image

    All tools require a PDFShift API key set via PDFSHIFT_API_KEY environment variable.
    Get your API key at https://pdfshift.io
    """
)

# API Configuration
PDFSHIFT_BASE_URL = "https://api.pdfshift.io/v3/convert"


class MarginConfig(BaseModel):
    """Margin configuration for PDF conversion."""
    top: Optional[str] = Field(None, description="Top margin (e.g., '10mm', '1in')")
    right: Optional[str] = Field(None, description="Right margin")
    bottom: Optional[str] = Field(None, description="Bottom margin")
    left: Optional[str] = Field(None, description="Left margin")


class HeaderFooterConfig(BaseModel):
    """Header/Footer configuration."""
    source: str = Field(..., description="HTML source for header/footer")
    height: Optional[str] = Field(None, description="Height in pixels or with unit")
    start_at: Optional[int] = Field(None, description="Page number to start showing header/footer")


class WatermarkConfig(BaseModel):
    """Watermark configuration."""
    text: Optional[str] = Field(None, description="Text for watermark")
    image: Optional[str] = Field(None, description="URL to image for watermark")
    offset_x: Optional[int] = Field(None, description="Horizontal offset")
    offset_y: Optional[int] = Field(None, description="Vertical offset")
    rotate: Optional[int] = Field(None, description="Rotation angle in degrees")
    font_size: Optional[int] = Field(None, description="Font size for text watermark")
    font_family: Optional[str] = Field(None, description="Font family for text watermark")
    font_color: Optional[str] = Field(None, description="Font color (hex)")
    font_opacity: Optional[int] = Field(None, description="Font opacity (0-100)")


class ProtectionConfig(BaseModel):
    """PDF protection/encryption configuration."""
    author: Optional[str] = Field(None, description="Author password")
    user: Optional[str] = Field(None, description="User password")
    no_print: Optional[bool] = Field(None, description="Disable printing")
    no_copy: Optional[bool] = Field(None, description="Disable copying")
    no_modify: Optional[bool] = Field(None, description="Disable modification")


def get_api_key() -> str:
    """Get the PDFShift API key from environment."""
    api_key = os.environ.get("PDFSHIFT_API_KEY")
    if not api_key:
        raise ValueError(
            "PDFSHIFT_API_KEY environment variable is not set. "
            "Get your API key at https://pdfshift.io"
        )
    return api_key


def build_payload(
    source: str,
    sandbox: bool = False,
    encode: bool = True,
    landscape: bool = False,
    format: str = "A4",
    margin: Optional[dict] = None,
    header: Optional[dict] = None,
    footer: Optional[dict] = None,
    watermark: Optional[dict] = None,
    protection: Optional[dict] = None,
    css: Optional[str] = None,
    javascript: Optional[str] = None,
    delay: Optional[int] = None,
    use_print: bool = False,
    disable_javascript: bool = False,
    disable_backgrounds: bool = False,
    lazy_load_images: bool = False,
    pages: Optional[str] = None,
    zoom: Optional[float] = None,
    metadata: Optional[dict] = None,
) -> dict:
    """Build the API request payload."""
    payload = {
        "source": source,
        "sandbox": sandbox,
        "encode": encode,
    }

    if landscape:
        payload["landscape"] = landscape
    if format != "A4":
        payload["format"] = format
    if margin:
        payload["margin"] = {k: v for k, v in margin.items() if v is not None}
    if header:
        payload["header"] = {k: v for k, v in header.items() if v is not None}
    if footer:
        payload["footer"] = {k: v for k, v in footer.items() if v is not None}
    if watermark:
        payload["watermark"] = {k: v for k, v in watermark.items() if v is not None}
    if protection:
        payload["protection"] = {k: v for k, v in protection.items() if v is not None}
    if css:
        payload["css"] = css
    if javascript:
        payload["javascript"] = javascript
    if delay is not None:
        payload["delay"] = delay
    if use_print:
        payload["use_print"] = use_print
    if disable_javascript:
        payload["disable_javascript"] = disable_javascript
    if disable_backgrounds:
        payload["disable_backgrounds"] = disable_backgrounds
    if lazy_load_images:
        payload["lazy_load_images"] = lazy_load_images
    if pages:
        payload["pages"] = pages
    if zoom is not None:
        payload["zoom"] = zoom
    if metadata:
        payload["metadata"] = metadata

    return payload


async def make_conversion_request(endpoint: str, payload: dict) -> dict:
    """Make the conversion request to PDFShift API."""
    api_key = get_api_key()

    headers = {
        "X-API-Key": api_key,
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{PDFSHIFT_BASE_URL}/{endpoint}",
            json=payload,
            headers=headers
        )

        if response.status_code != 200:
            error_msg = response.text
            try:
                error_data = response.json()
                error_msg = error_data.get("error", error_msg)
            except Exception:
                pass
            raise Exception(f"PDFShift API error ({response.status_code}): {error_msg}")

        # Response is base64 encoded if encode=True
        if payload.get("encode", False):
            return {
                "success": True,
                "data": response.text,
                "encoding": "base64",
                "content_type": f"application/{endpoint}" if endpoint == "pdf" else f"image/{endpoint}"
            }
        else:
            # Return raw binary as base64 anyway for MCP transport
            return {
                "success": True,
                "data": base64.b64encode(response.content).decode("utf-8"),
                "encoding": "base64",
                "content_type": f"application/{endpoint}" if endpoint == "pdf" else f"image/{endpoint}"
            }


@mcp.tool
async def convert_to_pdf(
    source: str,
    sandbox: bool = False,
    landscape: bool = False,
    format: str = "A4",
    margin_top: Optional[str] = None,
    margin_right: Optional[str] = None,
    margin_bottom: Optional[str] = None,
    margin_left: Optional[str] = None,
    header_html: Optional[str] = None,
    header_height: Optional[str] = None,
    footer_html: Optional[str] = None,
    footer_height: Optional[str] = None,
    watermark_text: Optional[str] = None,
    watermark_image: Optional[str] = None,
    watermark_opacity: Optional[int] = None,
    css: Optional[str] = None,
    javascript: Optional[str] = None,
    delay: Optional[int] = None,
    use_print: bool = False,
    disable_javascript: bool = False,
    disable_backgrounds: bool = False,
    lazy_load_images: bool = False,
    pages: Optional[str] = None,
    zoom: Optional[float] = None,
    author: Optional[str] = None,
    title: Optional[str] = None,
    subject: Optional[str] = None,
    protection_user_password: Optional[str] = None,
    protection_owner_password: Optional[str] = None,
    protection_no_print: bool = False,
    protection_no_copy: bool = False,
) -> dict:
    """
    Convert HTML content or a URL to a PDF document.

    Args:
        source: HTML content or URL to convert. URLs are auto-detected.
        sandbox: If True, generates watermarked test documents (free, no credits used).
        landscape: Generate PDF in landscape orientation.
        format: Page format - A4, Letter, Legal, A3, A5, or custom like '210mmx297mm'.
        margin_top: Top margin (e.g., '10mm', '1in', '20px').
        margin_right: Right margin.
        margin_bottom: Bottom margin.
        margin_left: Left margin.
        header_html: HTML content for page header.
        header_height: Header height (e.g., '50px').
        footer_html: HTML content for page footer.
        footer_height: Footer height (e.g., '50px').
        watermark_text: Text to use as watermark.
        watermark_image: URL to image for watermark.
        watermark_opacity: Watermark opacity (0-100).
        css: Additional CSS to inject into the document.
        javascript: JavaScript to execute before conversion.
        delay: Wait time in ms before conversion (max 10000).
        use_print: Use print stylesheet instead of screen.
        disable_javascript: Disable JavaScript execution.
        disable_backgrounds: Remove background images from PDF.
        lazy_load_images: Scroll page to trigger lazy-loaded images.
        pages: Pages to include (e.g., '1-3', '1,3,5', '2-5,8').
        zoom: Zoom level (0.1 to 2.0, default 1.0).
        author: PDF metadata - author name.
        title: PDF metadata - document title.
        subject: PDF metadata - document subject.
        protection_user_password: Password required to open the PDF.
        protection_owner_password: Password for full access.
        protection_no_print: Disable printing.
        protection_no_copy: Disable copying text.

    Returns:
        Dictionary with base64-encoded PDF data and metadata.
    """
    margin = None
    if any([margin_top, margin_right, margin_bottom, margin_left]):
        margin = {
            "top": margin_top,
            "right": margin_right,
            "bottom": margin_bottom,
            "left": margin_left,
        }

    header = None
    if header_html:
        header = {"source": header_html, "height": header_height}

    footer = None
    if footer_html:
        footer = {"source": footer_html, "height": footer_height}

    watermark = None
    if watermark_text or watermark_image:
        watermark = {
            "text": watermark_text,
            "image": watermark_image,
            "font_opacity": watermark_opacity,
        }

    protection = None
    if any([protection_user_password, protection_owner_password, protection_no_print, protection_no_copy]):
        protection = {
            "user": protection_user_password,
            "author": protection_owner_password,
            "no_print": protection_no_print if protection_no_print else None,
            "no_copy": protection_no_copy if protection_no_copy else None,
        }

    metadata = None
    if any([author, title, subject]):
        metadata = {
            "author": author,
            "title": title,
            "subject": subject,
        }

    payload = build_payload(
        source=source,
        sandbox=sandbox,
        landscape=landscape,
        format=format,
        margin=margin,
        header=header,
        footer=footer,
        watermark=watermark,
        protection=protection,
        css=css,
        javascript=javascript,
        delay=delay,
        use_print=use_print,
        disable_javascript=disable_javascript,
        disable_backgrounds=disable_backgrounds,
        lazy_load_images=lazy_load_images,
        pages=pages,
        zoom=zoom,
        metadata=metadata,
    )

    return await make_conversion_request("pdf", payload)


@mcp.tool
async def convert_to_png(
    source: str,
    sandbox: bool = False,
    full_page: bool = True,
    width: Optional[int] = None,
    height: Optional[int] = None,
    css: Optional[str] = None,
    javascript: Optional[str] = None,
    delay: Optional[int] = None,
    disable_javascript: bool = False,
    lazy_load_images: bool = False,
) -> dict:
    """
    Convert HTML content or a URL to a PNG image.

    Args:
        source: HTML content or URL to convert.
        sandbox: If True, generates watermarked test images (free).
        full_page: Capture the full scrollable page.
        width: Viewport width in pixels.
        height: Viewport height in pixels.
        css: Additional CSS to inject.
        javascript: JavaScript to execute before capture.
        delay: Wait time in ms before capture (max 10000).
        disable_javascript: Disable JavaScript execution.
        lazy_load_images: Scroll to trigger lazy-loaded images.

    Returns:
        Dictionary with base64-encoded PNG data and metadata.
    """
    payload = {
        "source": source,
        "sandbox": sandbox,
        "encode": True,
        "full_page": full_page,
    }

    if width:
        payload["viewport_width"] = width
    if height:
        payload["viewport_height"] = height
    if css:
        payload["css"] = css
    if javascript:
        payload["javascript"] = javascript
    if delay:
        payload["delay"] = delay
    if disable_javascript:
        payload["disable_javascript"] = disable_javascript
    if lazy_load_images:
        payload["lazy_load_images"] = lazy_load_images

    return await make_conversion_request("png", payload)


@mcp.tool
async def convert_to_jpeg(
    source: str,
    sandbox: bool = False,
    full_page: bool = True,
    quality: int = 80,
    width: Optional[int] = None,
    height: Optional[int] = None,
    css: Optional[str] = None,
    javascript: Optional[str] = None,
    delay: Optional[int] = None,
    disable_javascript: bool = False,
    lazy_load_images: bool = False,
) -> dict:
    """
    Convert HTML content or a URL to a JPEG image.

    Args:
        source: HTML content or URL to convert.
        sandbox: If True, generates watermarked test images (free).
        full_page: Capture the full scrollable page.
        quality: JPEG quality (1-100, default 80).
        width: Viewport width in pixels.
        height: Viewport height in pixels.
        css: Additional CSS to inject.
        javascript: JavaScript to execute before capture.
        delay: Wait time in ms before capture (max 10000).
        disable_javascript: Disable JavaScript execution.
        lazy_load_images: Scroll to trigger lazy-loaded images.

    Returns:
        Dictionary with base64-encoded JPEG data and metadata.
    """
    payload = {
        "source": source,
        "sandbox": sandbox,
        "encode": True,
        "full_page": full_page,
        "quality": quality,
    }

    if width:
        payload["viewport_width"] = width
    if height:
        payload["viewport_height"] = height
    if css:
        payload["css"] = css
    if javascript:
        payload["javascript"] = javascript
    if delay:
        payload["delay"] = delay
    if disable_javascript:
        payload["disable_javascript"] = disable_javascript
    if lazy_load_images:
        payload["lazy_load_images"] = lazy_load_images

    return await make_conversion_request("jpeg", payload)


@mcp.tool
async def convert_to_webp(
    source: str,
    sandbox: bool = False,
    full_page: bool = True,
    quality: int = 80,
    width: Optional[int] = None,
    height: Optional[int] = None,
    css: Optional[str] = None,
    javascript: Optional[str] = None,
    delay: Optional[int] = None,
    disable_javascript: bool = False,
    lazy_load_images: bool = False,
) -> dict:
    """
    Convert HTML content or a URL to a WEBP image.

    Args:
        source: HTML content or URL to convert.
        sandbox: If True, generates watermarked test images (free).
        full_page: Capture the full scrollable page.
        quality: WEBP quality (1-100, default 80).
        width: Viewport width in pixels.
        height: Viewport height in pixels.
        css: Additional CSS to inject.
        javascript: JavaScript to execute before capture.
        delay: Wait time in ms before capture (max 10000).
        disable_javascript: Disable JavaScript execution.
        lazy_load_images: Scroll to trigger lazy-loaded images.

    Returns:
        Dictionary with base64-encoded WEBP data and metadata.
    """
    payload = {
        "source": source,
        "sandbox": sandbox,
        "encode": True,
        "full_page": full_page,
        "quality": quality,
    }

    if width:
        payload["viewport_width"] = width
    if height:
        payload["viewport_height"] = height
    if css:
        payload["css"] = css
    if javascript:
        payload["javascript"] = javascript
    if delay:
        payload["delay"] = delay
    if disable_javascript:
        payload["disable_javascript"] = disable_javascript
    if lazy_load_images:
        payload["lazy_load_images"] = lazy_load_images

    return await make_conversion_request("webp", payload)


@mcp.tool
async def convert_html_to_pdf_simple(
    html: str,
    sandbox: bool = False,
) -> dict:
    """
    Simple HTML to PDF conversion with minimal options.

    Args:
        html: HTML content to convert to PDF.
        sandbox: If True, generates watermarked test document (free).

    Returns:
        Dictionary with base64-encoded PDF data.
    """
    payload = {
        "source": html,
        "sandbox": sandbox,
        "encode": True,
    }
    return await make_conversion_request("pdf", payload)


@mcp.tool
async def convert_url_to_pdf_simple(
    url: str,
    sandbox: bool = False,
) -> dict:
    """
    Simple URL to PDF conversion with minimal options.

    Args:
        url: URL of the webpage to convert to PDF.
        sandbox: If True, generates watermarked test document (free).

    Returns:
        Dictionary with base64-encoded PDF data.
    """
    payload = {
        "source": url,
        "sandbox": sandbox,
        "encode": True,
    }
    return await make_conversion_request("pdf", payload)


if __name__ == "__main__":
    mcp.run()
