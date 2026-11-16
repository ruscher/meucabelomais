import { defineConfig } from "@playwright/test";
import { channel } from "./scripts/lib/browser.mjs";

export default defineConfig({
  testDir: "./tests",
  timeout: 30_000,
  use: { baseURL: "http://127.0.0.1:4173", trace: "retain-on-failure", ...(channel ? { channel } : {}) },
  webServer: { command: "npm run dev", port: 4173, reuseExistingServer: false },
  projects: [
    { name: "desktop", use: { viewport: { width: 1440, height: 1000 } } },
    { name: "mobile", use: { viewport: { width: 390, height: 844 } } }
  ]
});
