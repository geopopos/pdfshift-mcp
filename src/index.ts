#!/usr/bin/env node

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const PDFSHIFT_API_BASE = "https://api.pdfshift.io/v3";

// Get API key from environment
const getApiKey = (): string => {
  const apiKey = process.env.PDFSHIFT_API_KEY;
  if (!apiKey) {
    throw new Error(
      "PDFSHIFT_API_KEY environment variable is required. Get your API key at https://app.pdfshift.io/"
    );
  }
  return apiKey;
};

// Common conversion options schema
const commonOptionsSchema = {
  sandbox: z
    .boolean()
    .optional()
    .describe(
      "Generate test documents without using credits (includes watermark)"
    ),
  encode: z
    .boolean()
    .optional()
    .describe("Return the result as Base64 encoded string instead of raw binary"),
  css: z
    .string()
    .optional()
    .describe("Additional CSS to append to the document (URL or CSS string)"),
  javascript: z
    .string()
    .optional()
    .describe(
      "JavaScript to execute before conversion (URL or JS code string)"
    ),
  delay: z
    .number()
    .min(0)
    .max(10000)
    .optional()
    .describe("Delay in milliseconds before capturing (max 10000ms)"),
  timeout: z
    .number()
    .min(0)
    .max(900)
    .optional()
    .describe("Timeout in seconds for page loading (max 900s)"),
  wait_for: z
    .string()
    .optional()
    .describe(
      "Name of a global function to wait for (must return truthy value)"
    ),
  wait_for_network: z
    .boolean()
    .optional()
    .describe("Wait for network idle (no requests in last 500ms)"),
  disable_javascript: z
    .boolean()
    .optional()
    .describe("Disable JavaScript execution in the document"),
  lazy_load_images: z
    .boolean()
    .optional()
    .describe("Scroll page to trigger lazy-loaded images"),
  use_print: z
    .boolean()
    .optional()
    .describe("Use print stylesheet instead of screen"),
};

// PDF-specific options schema
const pdfOptionsSchema = {
  ...commonOptionsSchema,
  landscape: z.boolean().optional().describe("Use landscape orientation"),
  format: z
    .string()
    .optional()
    .describe(
      "Page format: Letter, Legal, Tabloid, Ledger, A0-A5, or custom {width}x{height} (e.g., 8.5inx11in)"
    ),
  pages: z
    .string()
    .optional()
    .describe(
      "Pages to include: single (3), range (1-5), list (4,5,6), or combination (1-3,6,7)"
    ),
  zoom: z
    .number()
    .min(0.1)
    .max(2)
    .optional()
    .describe("Zoom level (0.1 to 2, default 1)"),
  disable_backgrounds: z
    .boolean()
    .optional()
    .describe("Remove background images from the PDF"),
  remove_blank: z
    .boolean()
    .optional()
    .describe("Remove the last page if it has no content"),
  margin: z
    .string()
    .optional()
    .describe(
      "Page margins as string (e.g., '10mm' for all sides, or '10mm 20mm' for top/bottom left/right)"
    ),
  header_html: z
    .string()
    .optional()
    .describe("HTML content for the page header"),
  header_height: z
    .string()
    .optional()
    .describe("Height of the header (e.g., '48px')"),
  footer_html: z
    .string()
    .optional()
    .describe("HTML content for the page footer"),
  footer_height: z
    .string()
    .optional()
    .describe("Height of the footer (e.g., '48px')"),
  author: z.string().optional().describe("PDF metadata: author name"),
  title: z.string().optional().describe("PDF metadata: document title"),
  subject: z.string().optional().describe("PDF metadata: document subject"),
  keywords: z.string().optional().describe("PDF metadata: document keywords"),
  protection_user_password: z
    .string()
    .optional()
    .describe("Password required to open the PDF"),
  protection_owner_password: z
    .string()
    .optional()
    .describe("Password required to modify the PDF"),
  protection_no_print: z
    .boolean()
    .optional()
    .describe("Disable printing of the PDF"),
  protection_no_copy: z
    .boolean()
    .optional()
    .describe("Disable copying content from the PDF"),
  watermark_text: z
    .string()
    .optional()
    .describe("Text watermark to add to the PDF"),
  watermark_opacity: z
    .number()
    .min(0)
    .max(100)
    .optional()
    .describe("Watermark opacity (0-100)"),
  watermark_rotation: z
    .number()
    .optional()
    .describe("Watermark rotation in degrees"),
};

// Image-specific options schema
const imageOptionsSchema = {
  ...commonOptionsSchema,
  viewport: z
    .string()
    .optional()
    .describe("Viewport size as {width}x{height} in pixels (default: 1280x1024)"),
  fullpage: z
    .boolean()
    .optional()
    .describe("Capture the full scrollable page"),
  css_selector: z
    .string()
    .optional()
    .describe("CSS selector of the element to capture"),
  clip_x: z.number().optional().describe("Clip region X coordinate"),
  clip_y: z.number().optional().describe("Clip region Y coordinate"),
  clip_width: z.number().optional().describe("Clip region width"),
  clip_height: z.number().optional().describe("Clip region height"),
  quality: z
    .number()
    .min(10)
    .max(100)
    .optional()
    .describe("Image quality for JPEG (10-100, default: 80)"),
  dpi: z
    .number()
    .optional()
    .describe("DPI scaling factor: 1, 2, or 4 (default: 1)"),
  transparent: z
    .boolean()
    .optional()
    .describe("Use transparent background (PNG only)"),
};

// Helper function to build request body
const buildPdfRequestBody = (
  source: string,
  options: Record<string, unknown>
): Record<string, unknown> => {
  const body: Record<string, unknown> = { source };

  // Add common options
  const simpleOptions = [
    "sandbox",
    "encode",
    "css",
    "javascript",
    "delay",
    "timeout",
    "wait_for",
    "wait_for_network",
    "disable_javascript",
    "lazy_load_images",
    "use_print",
    "landscape",
    "format",
    "pages",
    "zoom",
    "disable_backgrounds",
    "remove_blank",
  ];

  for (const opt of simpleOptions) {
    if (options[opt] !== undefined) {
      body[opt] = options[opt];
    }
  }

  // Handle margin
  if (options.margin) {
    body.margin = options.margin;
  }

  // Handle header
  if (options.header_html) {
    const header: Record<string, unknown> = { source: options.header_html };
    if (options.header_height) {
      header.height = options.header_height;
    }
    body.header = header;
  }

  // Handle footer
  if (options.footer_html) {
    const footer: Record<string, unknown> = { source: options.footer_html };
    if (options.footer_height) {
      footer.height = options.footer_height;
    }
    body.footer = footer;
  }

  // Handle metadata
  const metadataFields = ["author", "title", "subject", "keywords"];
  const metadata: Record<string, string> = {};
  for (const field of metadataFields) {
    if (options[field]) {
      metadata[field] = options[field] as string;
    }
  }
  if (Object.keys(metadata).length > 0) {
    body.metadata = metadata;
  }

  // Handle protection
  if (
    options.protection_user_password ||
    options.protection_owner_password ||
    options.protection_no_print ||
    options.protection_no_copy
  ) {
    const protection: Record<string, unknown> = {};
    if (options.protection_user_password) {
      protection.user_password = options.protection_user_password;
    }
    if (options.protection_owner_password) {
      protection.owner_password = options.protection_owner_password;
    }
    if (options.protection_no_print) {
      protection.no_print = true;
    }
    if (options.protection_no_copy) {
      protection.no_copy = true;
    }
    body.protection = protection;
  }

  // Handle watermark
  if (options.watermark_text) {
    const watermark: Record<string, unknown> = { text: options.watermark_text };
    if (options.watermark_opacity !== undefined) {
      watermark.opacity = options.watermark_opacity;
    }
    if (options.watermark_rotation !== undefined) {
      watermark.rotation = options.watermark_rotation;
    }
    body.watermark = watermark;
  }

  return body;
};

// Helper function to build image request body
const buildImageRequestBody = (
  source: string,
  options: Record<string, unknown>
): Record<string, unknown> => {
  const body: Record<string, unknown> = { source };

  // Add common options
  const simpleOptions = [
    "sandbox",
    "encode",
    "css",
    "javascript",
    "delay",
    "timeout",
    "wait_for",
    "wait_for_network",
    "disable_javascript",
    "lazy_load_images",
    "use_print",
    "viewport",
    "fullpage",
    "css_selector",
    "quality",
    "dpi",
    "transparent",
  ];

  for (const opt of simpleOptions) {
    if (options[opt] !== undefined) {
      body[opt] = options[opt];
    }
  }

  // Handle clip region
  if (
    options.clip_x !== undefined ||
    options.clip_y !== undefined ||
    options.clip_width !== undefined ||
    options.clip_height !== undefined
  ) {
    body.clip = {
      x: options.clip_x ?? 0,
      y: options.clip_y ?? 0,
      width: options.clip_width ?? 800,
      height: options.clip_height ?? 600,
    };
  }

  return body;
};

// Make API request to PDFShift
async function callPdfshiftApi(
  endpoint: string,
  body: Record<string, unknown>
): Promise<{ success: boolean; data?: string; error?: string; contentType?: string }> {
  const apiKey = getApiKey();

  try {
    const response = await fetch(`${PDFSHIFT_API_BASE}${endpoint}`, {
      method: "POST",
      headers: {
        "X-API-Key": apiKey,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const errorText = await response.text();
      let errorMessage: string;
      try {
        const errorJson = JSON.parse(errorText);
        errorMessage = errorJson.error || errorJson.message || errorText;
      } catch {
        errorMessage = errorText;
      }
      return {
        success: false,
        error: `PDFShift API error (${response.status}): ${errorMessage}`,
      };
    }

    const contentType = response.headers.get("content-type") || "";

    // If encode was requested, response will be text (base64)
    if (body.encode) {
      const base64Data = await response.text();
      return {
        success: true,
        data: base64Data,
        contentType,
      };
    }

    // Otherwise, convert binary to base64 for transport
    const arrayBuffer = await response.arrayBuffer();
    const base64Data = Buffer.from(arrayBuffer).toString("base64");
    return {
      success: true,
      data: base64Data,
      contentType,
    };
  } catch (error) {
    return {
      success: false,
      error: `Network error: ${error instanceof Error ? error.message : String(error)}`,
    };
  }
}

// Create the MCP server
const server = new McpServer({
  name: "pdfshift-mcp",
  version: "1.0.0",
});

// Register convert_to_pdf tool
server.tool(
  "convert_to_pdf",
  "Convert HTML content or a URL to a PDF document using PDFShift API",
  {
    source: z
      .string()
      .describe("HTML content or URL to convert to PDF"),
    ...pdfOptionsSchema,
  },
  async (args) => {
    const { source, ...options } = args;
    const body = buildPdfRequestBody(source, options);

    // Always encode for MCP transport
    body.encode = true;

    const result = await callPdfshiftApi("/convert/pdf", body);

    if (!result.success) {
      return {
        content: [
          {
            type: "text",
            text: `Error: ${result.error}`,
          },
        ],
        isError: true,
      };
    }

    return {
      content: [
        {
          type: "text",
          text: `PDF generated successfully. Base64 encoded data (${result.data?.length} characters):\n\n${result.data}`,
        },
      ],
    };
  }
);

// Register convert_to_png tool
server.tool(
  "convert_to_png",
  "Convert HTML content or a URL to a PNG image using PDFShift API",
  {
    source: z.string().describe("HTML content or URL to convert to PNG"),
    ...imageOptionsSchema,
  },
  async (args) => {
    const { source, ...options } = args;
    const body = buildImageRequestBody(source, options);

    // Always encode for MCP transport
    body.encode = true;

    const result = await callPdfshiftApi("/convert/png", body);

    if (!result.success) {
      return {
        content: [
          {
            type: "text",
            text: `Error: ${result.error}`,
          },
        ],
        isError: true,
      };
    }

    return {
      content: [
        {
          type: "text",
          text: `PNG generated successfully. Base64 encoded data (${result.data?.length} characters):\n\n${result.data}`,
        },
      ],
    };
  }
);

// Register convert_to_jpeg tool
server.tool(
  "convert_to_jpeg",
  "Convert HTML content or a URL to a JPEG image using PDFShift API",
  {
    source: z.string().describe("HTML content or URL to convert to JPEG"),
    ...imageOptionsSchema,
  },
  async (args) => {
    const { source, ...options } = args;
    const body = buildImageRequestBody(source, options);

    // Always encode for MCP transport
    body.encode = true;

    const result = await callPdfshiftApi("/convert/jpeg", body);

    if (!result.success) {
      return {
        content: [
          {
            type: "text",
            text: `Error: ${result.error}`,
          },
        ],
        isError: true,
      };
    }

    return {
      content: [
        {
          type: "text",
          text: `JPEG generated successfully. Base64 encoded data (${result.data?.length} characters):\n\n${result.data}`,
        },
      ],
    };
  }
);

// Register convert_to_webp tool
server.tool(
  "convert_to_webp",
  "Convert HTML content or a URL to a WebP image using PDFShift API",
  {
    source: z.string().describe("HTML content or URL to convert to WebP"),
    ...imageOptionsSchema,
  },
  async (args) => {
    const { source, ...options } = args;
    const body = buildImageRequestBody(source, options);

    // Always encode for MCP transport
    body.encode = true;

    const result = await callPdfshiftApi("/convert/webp", body);

    if (!result.success) {
      return {
        content: [
          {
            type: "text",
            text: `Error: ${result.error}`,
          },
        ],
        isError: true,
      };
    }

    return {
      content: [
        {
          type: "text",
          text: `WebP generated successfully. Base64 encoded data (${result.data?.length} characters):\n\n${result.data}`,
        },
      ],
    };
  }
);

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("PDFShift MCP Server running on stdio");
}

main().catch((error) => {
  console.error("Fatal error:", error);
  process.exit(1);
});
