// Abre o Chromium do Playwright; se ele não estiver instalado, usa o Google Chrome do sistema.
// Forçar um canal: MCM_BROWSER_CHANNEL=chrome (ou msedge, chrome-beta…).
import { existsSync } from "node:fs";
import { chromium } from "@playwright/test";

export const channel = process.env.MCM_BROWSER_CHANNEL || (existsSync(chromium.executablePath()) ? undefined : "chrome");

/** @param {import("@playwright/test").LaunchOptions} [options] */
export const launch = (options = {}) => chromium.launch({ ...(channel ? { channel } : {}), ...options });
