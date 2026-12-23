import type { NextConfig } from "next";

const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  // The browser only ever talks to this site, and these paths are passed on to the backend.
  // That avoids cross-site (CORS) rules and makes the API and MCP server work on the website's link too.
  async rewrites() {
    return ["/api/:path*", "/mcp", "/health"].map((path) => ({ source: path, destination: `${backendUrl}${path}` }));
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
